from __future__ import annotations

import json
import os
from pathlib import Path
import sqlite3
import sys


def data_dir() -> Path:
    return Path(os.environ.get("XDG_DATA_HOME", Path.home() / ".local/share")) / "saveorbit"


def managed_installation(base: Path) -> bool:
    """Recognize our own versioned layout, without executing a launcher."""
    try:
        base = base.resolve()
        current = (base / "current").resolve()
        return (current.is_relative_to(base / "releases")
                and json.loads((current / "release.json").read_text()).get("repository") == "pettersdark/SaveOrbit")
    except (OSError, ValueError):
        return False


def launcher_installation(home=None):
    shortcut = (home or Path.home()) / ".local/bin/saveorbit"
    try:
        if shortcut.is_symlink():
            target = shortcut.resolve()
            if (target.name == "launch.sh" and managed_installation(target.parent)
                    and "saveorbit_base=" in target.read_text()):
                return target.parent
    except OSError:
        pass
    return None


def installation_dir(executable=None, home=None) -> Path:
    """Installation is independent of XDG user data and follows the running binary."""
    if executable is not None or getattr(sys, "frozen", False):
        binary = Path(executable or sys.executable).resolve()
        base = binary.parent.parent.parent
        if binary.parent.parent.name == "releases" and managed_installation(base):
            return base
    return launcher_installation(home) or data_dir()


def config_dir() -> Path:
    return Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config")) / "saveorbit"


class Store:
    """Short-lived connections allow worker threads without sharing SQLite handles."""

    def __init__(self, directory: Path | None = None):
        self.directory = (Path(directory) if directory is not None else config_dir()).resolve()
        self.directory.mkdir(parents=True, exist_ok=True)
        self.db = self.directory / "state.sqlite3"
        with self.connect() as db:
            db.execute("CREATE TABLE IF NOT EXISTS settings (key TEXT PRIMARY KEY, value TEXT NOT NULL)")
            db.execute("CREATE TABLE IF NOT EXISTS games (id TEXT PRIMARY KEY, data TEXT NOT NULL)")

    def connect(self):
        return sqlite3.connect(self.db, timeout=20)

    def setting(self, key, default=None):
        with self.connect() as db:
            row = db.execute("SELECT value FROM settings WHERE key=?", (key,)).fetchone()
        return json.loads(row[0]) if row else default

    def set_setting(self, key, value):
        with self.connect() as db:
            db.execute("INSERT OR REPLACE INTO settings VALUES (?,?)", (key, json.dumps(value)))

    def games(self):
        with self.connect() as db:
            rows = db.execute("SELECT data FROM games ORDER BY id").fetchall()
        return sorted((json.loads(row[0]) for row in rows), key=lambda g: g["name"].casefold())

    def save_game(self, game):
        with self.connect() as db:
            db.execute("INSERT OR REPLACE INTO games VALUES (?,?)", (game["id"], json.dumps(game)))

    def merge(self, discovered):
        existing = {g["id"]: g for g in self.games()}
        for game in discovered:
            previous = existing.get(game["id"], {})
            # Preserve user corrections and confirmed associations across discovery/renames.
            for key in ("title", "binding", "manual_path", "prefix_override"):
                if key in previous:
                    game[key] = previous[key]
            self.save_game(game)
        return self.games()
