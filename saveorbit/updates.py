"""Versioned user installs and fail-closed updates from the project's GitHub releases."""
from __future__ import annotations

from contextlib import contextmanager
import fcntl
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import shlex
import shutil
import subprocess
import tarfile
import tempfile
from urllib.parse import urlparse
import uuid

from . import __version__
from .network import download, get_json
from .state import installation_dir

REPOSITORY = "pettersdark/SaveOrbit"
ASSET = "SaveOrbit-v{version}-linux-x86_64.tar.gz"
VERSION = re.compile(r"^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)$")
MAX_ARCHIVE = 700 * 1024 * 1024
MAX_EXPANDED = 2 * 1024 * 1024 * 1024


def version_tuple(value):
    if not VERSION.fullmatch(value):
        raise ValueError("invalid_version")
    return tuple(map(int, value.split(".")))


def select_release(releases, current=__version__):
    """Include tagged previews: the initial test channel is explicitly preview-capable."""
    choices = []
    for release in releases:
        if release.get("draft"):
            continue
        version = release.get("tag_name", "").removeprefix("v")
        if not VERSION.fullmatch(version) or version_tuple(version) <= version_tuple(current):
            continue
        for asset in release.get("assets", []):
            if asset.get("name") != ASSET.format(version=version):
                continue
            digest = asset.get("digest", "") or ""
            url = asset.get("browser_download_url", "")
            parsed = urlparse(url)
            if parsed.scheme != "https" or parsed.netloc != "github.com" or not parsed.path.startswith(f"/{REPOSITORY}/releases/download/v{version}/"):
                continue
            if not re.fullmatch(r"sha256:[a-f0-9]{64}", digest):
                continue
            size = asset.get("size", 0)
            if not isinstance(size, int) or not 0 < size <= MAX_ARCHIVE:
                continue
            choices.append(dict(version=version, url=url, sha256=digest[7:], size=size,
                                prerelease=bool(release.get("prerelease"))))
    return max(choices, key=lambda r: version_tuple(r["version"]), default=None)


def check_updates():
    releases = get_json(f"https://api.github.com/repos/{REPOSITORY}/releases?per_page=30")
    if not isinstance(releases, list):
        raise RuntimeError("invalid_release_response")
    return select_release(releases)


def extract_archive(archive: Path, target: Path):
    """Reject links, special files, duplicate paths, traversal, and oversized archives."""
    seen, total = set(), 0
    with tarfile.open(archive, "r:gz") as stream:
        for member in stream:
            name = PurePosixPath(member.name)
            if (name.is_absolute() or ".." in name.parts or not name.parts
                    or name.parts[0] != "SaveOrbit" or str(name) in seen
                    or not (member.isdir() or member.isfile())):
                raise ValueError("unsafe_archive")
            seen.add(str(name))
            total += member.size
            if total > MAX_EXPANDED or len(seen) > 30000:
                raise ValueError("archive_too_large")
            destination = target.joinpath(*name.parts)
            if member.isdir():
                destination.mkdir(parents=True, exist_ok=True)
                continue
            destination.parent.mkdir(parents=True, exist_ok=True)
            with stream.extractfile(member) as source, destination.open("xb") as out:
                shutil.copyfileobj(source, out)
            destination.chmod(0o755 if member.mode & 0o111 else 0o644)
    root = target / "SaveOrbit"
    if not (root / "SaveOrbit").is_file() or not (root / "release.json").is_file():
        raise ValueError("invalid_package")
    return root


@contextmanager
def installation_lock(base):
    base.mkdir(parents=True, exist_ok=True)
    with (base / ".install.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        yield


def atomic_link(target: Path, link: Path):
    temp = link.with_name(f".{link.name}-{uuid.uuid4().hex}")
    temp.symlink_to(target)
    try:
        temp.replace(link)
    finally:
        temp.unlink(missing_ok=True)


class PackageHealthError(RuntimeError):
    def __init__(self, details):
        super().__init__("package_health_failed")
        self.details = details[-12000:]


def health_check(root: Path):
    with tempfile.TemporaryDirectory(prefix="saveorbit-health-") as temporary:
        folder = Path(temporary)
        environment = dict(os.environ, QT_QPA_PLATFORM="offscreen", SDL_VIDEODRIVER="dummy",
                           XDG_CONFIG_HOME=str(folder / "config"), XDG_DATA_HOME=str(folder / "data"),
                           XDG_CACHE_HOME=str(folder / "cache"))
        expected = json.loads((root / "release.json").read_text())["version"]
        reported = subprocess.run([str(root / "SaveOrbit"), "--version"], env=environment,
                                  capture_output=True, text=True, timeout=15)
        if reported.returncode or reported.stdout.strip() != expected:
            raise PackageHealthError((reported.stderr or reported.stdout or "Unexpected application version"))
        result = subprocess.run([str(root / "SaveOrbit"), "--health-check"], env=environment,
                                capture_output=True, timeout=45)
        if result.returncode:
            raise PackageHealthError(result.stderr.decode("utf-8", errors="replace") or "Startup check failed")


def install_package(source: Path, base: Path | None = None, validate=health_check):
    base = base or installation_dir()
    metadata = json.loads((source / "release.json").read_text())
    version = metadata["version"]
    version_tuple(version)
    if metadata.get("repository") != REPOSITORY:
        raise ValueError("wrong_repository")
    with installation_lock(base):
        releases = base / "releases"
        releases.mkdir(exist_ok=True)
        destination = releases / version
        if destination.exists():
            raise RuntimeError("version_already_installed")
        stage = releases / f".incoming-{uuid.uuid4().hex}"
        try:
            shutil.copytree(source, stage)
            validate(stage)
            stage.rename(destination)
            current = base / "current"
            old = current.resolve() if current.is_symlink() else None
            if old and old.is_relative_to(releases.resolve()) and old.is_dir():
                atomic_link(old, base / "previous")
            atomic_link(destination.resolve(), current)
        finally:
            if stage.exists():
                shutil.rmtree(stage)
    return destination


def install_update(release, base=None, cancel=None):
    base = base or installation_dir()
    base.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".download-", dir=base) as temporary:
        folder = Path(temporary)
        archive = folder / "update.tar.gz"
        received = download(release["url"], archive, MAX_ARCHIVE, cancel)
        with archive.open("rb") as stream:
            digest = hashlib.file_digest(stream, "sha256").hexdigest()
        if received != release["size"] or digest != release["sha256"]:
            raise ValueError("checksum_failed")
        package = extract_archive(archive, folder / "unpacked")
        if json.loads((package / "release.json").read_text()).get("version") != release["version"]:
            raise ValueError("version_mismatch")
        if cancel and cancel.is_set():
            raise RuntimeError("cancelled")
        return install_package(package, base)


def rollback(base=None, validate=health_check):
    base = base or installation_dir()
    with installation_lock(base):
        previous = base / "previous"
        if not previous.is_symlink():
            raise RuntimeError("no_previous_version")
        target = previous.resolve()
        if not target.is_relative_to((base / "releases").resolve()) or not target.is_dir():
            raise ValueError("invalid_previous_version")
        validate(target)
        old = (base / "current").resolve()
        atomic_link(target, base / "current")
        atomic_link(old, previous)
    return target


def desktop_exec_line(launcher):
    escaped = str(launcher).replace("\\", "\\\\").replace('"', '\\"').replace('`', '\\`').replace('$', '\\$').replace('%', '%%')
    return f'Exec="{escaped}"'


def create_launchers(base=None, home=None, previous_base=None):
    base = (base or installation_dir()).resolve()
    home = home or Path.home()
    launcher = base / "launch.sh"
    quoted = shlex.quote(str(base))
    launcher.write_text(
        "#!/bin/sh\n" + "saveorbit_base=" + quoted + "\n"
        'if [ "$#" -gt 0 ]; then exec "$saveorbit_base/current/SaveOrbit" "$@"; fi\n'
        '"$saveorbit_base/current/SaveOrbit"\n'
        'saveorbit_status=$?\n'
        'case "$saveorbit_status" in 0|73|130|143) exit "$saveorbit_status" ;; esac\n'
        'if [ -L "$saveorbit_base/previous" ] && [ -x "$saveorbit_base/previous/SaveOrbit" ]; then\n'
        '  saveorbit_fallback=$(readlink "$saveorbit_base/previous")\n'
        '  ln -s "$saveorbit_fallback" "$saveorbit_base/.recover-$$" && mv -Tf "$saveorbit_base/.recover-$$" "$saveorbit_base/current" || exit "$saveorbit_status"\n'
        '  exec "$saveorbit_base/current/SaveOrbit"\n'
        'fi\nexit "$saveorbit_status"\n')
    launcher.chmod(0o755)
    bin_dir = home / ".local/bin"
    bin_dir.mkdir(parents=True, exist_ok=True)
    shortcut = bin_dir / "saveorbit"
    if shortcut.exists() or shortcut.is_symlink():
        if not shortcut.is_symlink():
            raise RuntimeError("launcher_path_in_use")
        if shortcut.resolve() != launcher:
            if previous_base is None or shortcut.resolve() != previous_base / "launch.sh":
                raise RuntimeError("launcher_path_in_use")
            atomic_link(launcher, shortcut)
    else:
        shortcut.symlink_to(launcher)
    applications = Path(os.environ.get("XDG_DATA_HOME", home / ".local/share")) / "applications"
    applications.mkdir(parents=True, exist_ok=True)
    (applications / "SaveOrbit.desktop").write_text(
        '[Desktop Entry]\nType=Application\nName=SaveOrbit\nComment=Find your game saves / Encuentra tus partidas\n'
        f'{desktop_exec_line(launcher)}\nIcon={base / "icon.svg"}\nTerminal=false\nCategories=Game;Utility;\n')
    return launcher
