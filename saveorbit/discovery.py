from __future__ import annotations

import hashlib
from pathlib import Path
import shlex
import struct
import vdf


def text_vdf(path):
    with Path(path).open(encoding="utf-8", errors="replace") as stream:
        return vdf.load(stream)


def steam_roots(home: Path | None = None):
    home = home or Path.home()
    candidates = [home / ".local/share/Steam", home / ".steam/steam", home / ".steam/root",
                  home / ".var/app/com.valvesoftware.Steam/.local/share/Steam"]
    return sorted({p.resolve() for p in candidates if p.is_dir()})


def discover(roots=None):
    games, libraries, warnings = {}, set(), []
    for root in roots if roots is not None else steam_roots():
        root = Path(root).resolve()
        libraries.add(root)
        library_file = root / "steamapps/libraryfolders.vdf"
        if library_file.exists():
            try:
                for item in text_vdf(library_file).get("libraryfolders", {}).values():
                    path = item.get("path") if isinstance(item, dict) else item
                    if path:
                        libraries.add(Path(path).expanduser().resolve())
            except (OSError, ValueError, SyntaxError) as exc:
                warnings.append(f"{library_file}: {exc}")
        userdata = root / "userdata"
        for shortcuts in sorted(userdata.glob("*/config/shortcuts.vdf")):
            try:
                with shortcuts.open("rb") as stream:
                    entries = vdf.binary_load(stream).get("shortcuts", {})
                for entry in entries.values():
                    name = entry.get("AppName", entry.get("appname", "")).strip()
                    if not name:
                        continue
                    raw_id = int(entry.get("appid", 0)) & 0xFFFFFFFF
                    identity = f"external:{shortcuts.parent.parent.name}:{raw_id}:{root}"
                    prefix = root / "steamapps/compatdata" / str(raw_id) / "pfx"
                    launch = entry.get("LaunchOptions", entry.get("launchoptions", ""))
                    # Only parse, never execute launch options.
                    try:
                        tokens = shlex.split(launch)
                    except ValueError:
                        tokens = []
                    for token in tokens:
                        if token.startswith("STEAM_COMPAT_DATA_PATH="):
                            prefix = Path(token.split("=", 1)[1]).expanduser() / "pfx"
                    start = entry.get("StartDir", entry.get("startdir", "")).strip('"')
                    games[identity] = dict(id=identity, name=name, source="external", steam_id="",
                                           root=str(root), install=start,
                                           prefix=str(prefix) if prefix.is_dir() else "")
            except (OSError, ValueError, SyntaxError, TypeError, EOFError, struct.error) as exc:
                warnings.append(f"{shortcuts}: {exc}")
    for library in sorted(libraries):
        if not library.is_dir():
            warnings.append(f"Unavailable Steam library: {library}")
            continue
        for manifest in sorted((library / "steamapps").glob("appmanifest_*.acf")):
            try:
                entry = text_vdf(manifest)["AppState"]
                appid = str(entry["appid"])
                identity = f"steam:{appid}:{library}"
                prefix = library / "steamapps/compatdata" / appid / "pfx"
                games[identity] = dict(id=identity, name=entry["name"], source="steam", steam_id=appid,
                                       root=str(library), install=str(library / "steamapps/common" / entry["installdir"]),
                                       prefix=str(prefix) if prefix.is_dir() else "")
            except (OSError, ValueError, SyntaxError, KeyError, TypeError) as exc:
                warnings.append(f"{manifest}: {exc}")
    return list(games.values()), warnings


def manual_game(name):
    name = name.strip()
    if not name:
        raise ValueError("empty_name")
    identity = "manual:" + hashlib.sha256(name.encode()).hexdigest()[:20]
    return dict(id=identity, name=name, source="manual", steam_id="", root="", install="", prefix="")
