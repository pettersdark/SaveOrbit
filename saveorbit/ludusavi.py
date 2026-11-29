from __future__ import annotations

from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import threading
import time
import unicodedata

import yaml

from .network import download
from .state import config_dir

MANIFEST_URL = "https://raw.githubusercontent.com/mtkennerly/ludusavi-manifest/master/data/manifest.yaml"


def normalize(name):
    return re.sub(r"[^\w]", "", unicodedata.normalize("NFKC", name).casefold())


def binary_path():
    override = os.environ.get("SAVEORBIT_LUDUSAVI")
    bundled = Path(__file__).parent / "vendor/ludusavi"
    development = Path(__file__).parent.parent / "vendor/ludusavi"
    found = override or next((str(p) for p in (bundled, development) if p.is_file()), None) or shutil.which("ludusavi")
    if not found:
        raise RuntimeError("ludusavi_missing")
    return str(found)


class Ludusavi:
    def __init__(self, directory=None, binary=None):
        self.directory = (Path(directory) if directory else config_dir() / "ludusavi").resolve()
        self.directory.mkdir(parents=True, exist_ok=True)
        self.binary = binary or binary_path()
        if not self.ready:
            bundled = Path(__file__).parent / "vendor/manifest.yaml"
            development = Path(__file__).parent.parent / "vendor/manifest.yaml"
            source = next((p for p in (bundled, development) if p.is_file()), None)
            if source:
                shutil.copyfile(source, self.directory / "manifest.yaml")

    @property
    def ready(self):
        return (self.directory / "manifest.yaml").is_file()

    def update_catalog(self, cancel=None):
        target = self.directory / "manifest.download"
        download(MANIFEST_URL, target, 64 * 1024 * 1024, cancel)
        try:
            parsed = yaml.load(target.read_text(), Loader=getattr(yaml, "CSafeLoader", yaml.SafeLoader))
            if not isinstance(parsed, dict) or not parsed or not all(isinstance(x, dict) for x in parsed.values()):
                raise ValueError("invalid_catalog")
            if cancel and cancel.is_set():
                raise RuntimeError("cancelled")
            target.replace(self.directory / "manifest.yaml")
        finally:
            target.unlink(missing_ok=True)
        return len(parsed)

    def configure(self, games):
        roots = {g["root"] for g in games if g.get("root")}
        configuration = {
            "runtime": {"threads": 2, "networkSecurity": "safe"},
            "release": {"check": False}, "manifest": {"enable": True},
            "roots": [{"path": p, "store": "steam"} for p in sorted(roots)],
            "backup": {"path": str(self.directory / "unused-backups")},
            "restore": {"path": str(self.directory / "unused-backups")},
            "cloud": {"synchronize": False},
            "customGames": [],
        }
        # Extend known titles with explicit install-directory context, never replacement rules.
        for g in games:
            if g.get("title") and g.get("install"):
                configuration["roots"].append({"path": str(Path(g["install"]).parent), "store": "other"})
                configuration["customGames"].append({"name": g["title"], "integration": "extend",
                                                     "installDir": [Path(g["install"]).name]})
        temp = self.directory / "config.pending"
        temp.write_text(json.dumps(configuration))
        temp.replace(self.directory / "config.yaml")

    def run(self, arguments, cancel=None, timeout=120):
        if not self.ready:
            raise RuntimeError("catalog_missing")
        command = [self.binary, "--config", str(self.directory), "--no-manifest-update", *arguments]
        # Bounded files instead of pipes prevent blocked buffers during large scans.
        with tempfile.TemporaryFile() as output, tempfile.TemporaryFile() as errors:
            process = subprocess.Popen(command, stdout=output, stderr=errors, stdin=subprocess.DEVNULL)
            deadline = time.monotonic() + timeout
            try:
                while process.poll() is None:
                    if cancel and cancel.is_set():
                        raise RuntimeError("cancelled")
                    if time.monotonic() > deadline:
                        raise RuntimeError("scan_timeout")
                    if os.fstat(output.fileno()).st_size > 64 * 1024 * 1024:
                        raise RuntimeError("response_too_large")
                    time.sleep(0.05)
            finally:
                if process.poll() is None:
                    process.kill()
                process.wait()
            output.seek(0)
            try:
                data = json.load(output)
            except (ValueError, UnicodeError) as exc:
                raise RuntimeError("invalid_ludusavi_response") from exc
            if not isinstance(data, dict) or not isinstance(data.get("games"), dict):
                raise RuntimeError("invalid_ludusavi_response")
            return process.returncode, data

    def match(self, game, query=None, cancel=None):
        name = (query or game["name"]).strip()
        args = ["find", "--api", "--multiple", "--normalized"]
        if not query and game.get("steam_id"):
            args += ["--steam-id", game["steam_id"]]
        code, result = self.run([*args, "--", name], cancel)
        matches = result["games"]
        if code and not result.get("errors", {}).get("unknownGames"):
            raise RuntimeError("catalog_query_failed")
        automatic = ""
        if len(matches) == 1:
            title = next(iter(matches))
            if normalize(title) == normalize(name) or (not query and game.get("steam_id")):
                automatic = title
        if not matches:
            _, result = self.run(["find", "--api", "--multiple", "--fuzzy", "--", name], cancel)
            matches = result["games"]
        candidates = sorted(matches, key=lambda t: (-(matches[t].get("score") or 0), t))[:30]
        return {"automatic": automatic if not query else "", "candidates": candidates}

    def scan(self, game, cancel=None):
        if not game.get("title"):
            raise RuntimeError("not_linked")
        args = ["backup", "--preview", "--api", "--no-cloud-sync"]
        prefix = game.get("prefix_override") or game.get("prefix")
        if prefix:
            if not (Path(prefix).expanduser() / "drive_c").is_dir():
                raise RuntimeError("invalid_prefix")
            args += ["--wine-prefix", str(Path(prefix).expanduser())]
        code, result = self.run([*args, "--", game["title"]], cancel)
        if result.get("errors", {}).get("unknownGames"):
            raise RuntimeError("title_removed")
        info = result["games"].get(game["title"], {})
        warnings, files = [], []
        for path, item in info.get("files", {}).items():
            if item.get("failed") or item.get("error"):
                warnings.append(path)
            elif not item.get("ignored"):
                files.append({"path": path, "bytes": item.get("bytes", 0)})
        # Linux Wine registry files are resolved by Ludusavi. Native registry entries
        # are never claimed as copied/usable files by this read-only application.
        if info.get("registry"):
            warnings.append("registry_entries")
        partial = bool(code or result.get("errors") or warnings or info.get("decision") == "Ignored")
        return dict(files=sorted(files, key=lambda f: f["path"]), warnings=warnings,
                    state="partial" if partial else "found" if files else "empty",
                    scanned_at=datetime.now(timezone.utc).isoformat())


def scan_manual(path, cancel=None):
    root = Path(path).expanduser()
    if not root.is_absolute() or not root.is_dir() or root.is_symlink():
        raise ValueError("invalid_directory")
    files, warnings = [], []
    def onerror(error):
        warnings.append(str(error))
    for parent, directories, names in os.walk(root, followlinks=False, onerror=onerror):
        directories[:] = [d for d in directories if not (Path(parent) / d).is_symlink()]
        if cancel and cancel.is_set():
            raise RuntimeError("cancelled")
        for name in names:
            item = Path(parent) / name
            if item.is_symlink():
                warnings.append(str(item))
                continue
            try:
                if item.is_file():
                    files.append({"path": str(item), "bytes": item.stat().st_size})
            except OSError:
                warnings.append(str(item))
            if len(files) > 20000:
                raise RuntimeError("too_many_files")
    return dict(files=files, warnings=warnings, state="partial" if warnings else "found" if files else "empty",
                scanned_at=datetime.now(timezone.utc).isoformat())
