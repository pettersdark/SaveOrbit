from __future__ import annotations

import locale
from pathlib import Path
import threading
from urllib.error import URLError, HTTPError

from PySide6.QtCore import QObject, Property, Signal, Slot, QTimer

from . import __version__
from .discovery import discover, manual_game, steam_roots
from .i18n import translate, TEXT
from .ludusavi import Ludusavi, scan_manual
from .state import Store, installation_dir
from . import updates


class Bridge(QObject):
    changed = Signal()
    gamesChanged = Signal()
    jobFinished = Signal(object, object, object)
    showCandidates = Signal()

    def __init__(self, store=None, network=True):
        super().__init__()
        self.store = store or Store()
        self.network = network
        self._games = self.store.games()
        self._selected_id = self._games[0]["id"] if self._games else ""
        language = (locale.getlocale()[0] or "en").split("_")[0]
        self._language = self.store.setting("language", "es" if language == "es" else "en")
        self._theme = self.store.setting("theme", "dark")
        self._busy = False
        self._status = "ready"
        self._candidates = []
        self._folders = []
        self._folder_path = str(Path.home())
        self._release = None
        self._update_text = ""
        self._pending_restart = False
        self._cancel = threading.Event()
        self._results = {}
        self._ludusavi = None
        self.jobFinished.connect(self._finish)

    def ludusavi(self):
        if self._ludusavi is None:
            self._ludusavi = Ludusavi(self.store.directory / "ludusavi")
        return self._ludusavi

    @Property(str, notify=changed)
    def language(self): return self._language
    @Property(str, notify=changed)
    def theme(self): return self._theme
    @Property(bool, notify=changed)
    def busy(self): return self._busy
    @Property(str, notify=changed)
    def status(self): return self._status
    @Property(str, constant=True)
    def version(self): return __version__
    @Property('QVariantList', notify=gamesChanged)
    def games(self): return self._games
    @Property('QVariantMap', notify=changed)
    def selected(self):
        game = next((g for g in self._games if g["id"] == self._selected_id), {})
        return {**game, **self._results.get(self._selected_id, {})}
    @Property('QStringList', notify=changed)
    def candidates(self): return self._candidates
    @Property('QVariantList', notify=changed)
    def folders(self): return self._folders
    @Property(str, notify=changed)
    def folderPath(self): return self._folder_path
    @Property(bool, notify=changed)
    def catalogReady(self): return (self.store.directory / "ludusavi/manifest.yaml").is_file()
    @Property(bool, notify=changed)
    def autoCheck(self): return self.store.setting("auto_check", True)
    @Property(bool, notify=changed)
    def autoInstall(self): return self.store.setting("auto_install", False)
    @Property(bool, notify=changed)
    def updateAvailable(self): return bool(self._release) and not self._pending_restart
    @Property(str, notify=changed)
    def updateVersion(self): return self._release["version"] if self._release else ""
    @Property(str, notify=changed)
    def updateText(self): return self._update_text
    @Property(bool, notify=changed)
    def pendingRestart(self): return self._pending_restart

    @Slot(str, result=str)
    def tr(self, key): return translate(key, self._language)

    @Slot(str)
    def setLanguage(self, value):
        if value in ("es", "en"):
            self._language = value
            self.store.set_setting("language", value)
            self.changed.emit()

    @Slot(str)
    def setTheme(self, value):
        if value in ("dark", "light"):
            self._theme = value
            self.store.set_setting("theme", value)
            self.changed.emit()

    @Slot(bool)
    def setAutoCheck(self, value):
        self.store.set_setting("auto_check", value)
        self.changed.emit()

    @Slot(bool)
    def setAutoInstall(self, value):
        self.store.set_setting("auto_install", value)
        if value: self.store.set_setting("auto_check", True)
        self.changed.emit()

    def _job(self, task, callback):
        if self._busy:
            return
        self._busy, self._status = True, "working"
        self._cancel = threading.Event()
        self.changed.emit()
        def execute():
            try:
                self.jobFinished.emit(callback, task(self._cancel), None)
            except Exception as exc:
                self.jobFinished.emit(callback, None, exc)
        threading.Thread(target=execute, daemon=True).start()

    @Slot(object, object, object)
    def _finish(self, callback, result, error):
        self._busy = False
        self._status = "done"
        if error:
            code = str(error)
            self._status = code if code in TEXT else "network_error" if isinstance(error, (URLError, HTTPError, TimeoutError)) else "error"
        else:
            try:
                callback(result)
            except Exception as exc:
                self._status = str(exc) if str(exc) in TEXT else "error"
        self.changed.emit()

    @Slot()
    def cancel(self): self._cancel.set()

    @Slot(str)
    def selectGame(self, identity):
        if not self._busy:
            self._selected_id = identity
            self._candidates = []
            self.changed.emit()

    def _save(self, game):
        self.store.save_game(game)
        self._games = self.store.games()
        self.gamesChanged.emit()

    @Slot()
    def discoverGames(self):
        def work(cancel):
            found, warnings = discover([*steam_roots(), *map(Path, self.store.setting("roots", []))])
            previous = {g["id"]: g for g in self._games}
            tool = self.ludusavi() if self.catalogReady else None
            if tool: tool.configure(self._games)
            for game in found:
                if cancel.is_set(): raise RuntimeError("cancelled")
                known = previous.get(game["id"], {})
                if tool and not known.get("title") and not known.get("manual_path"):
                    match = tool.match(game, cancel=cancel)
                    if match["automatic"]:
                        game.update(title=match["automatic"], binding="automatic")
                    else:
                        game["match_state"] = "ambiguous" if match["candidates"] else "not_linked"
            return found, warnings
        def completed(result):
            self._games = self.store.merge(result[0])
            self.gamesChanged.emit()
            if not any(g["id"] == self._selected_id for g in self._games):
                self._selected_id = self._games[0]["id"] if self._games else ""
            if result[1]: self._status = "detect_warnings"
        self._job(work, completed)

    @Slot(str)
    def addGame(self, name):
        if self._busy: return
        try:
            game = manual_game(name)
            existing = next((g for g in self._games if g["id"] == game["id"]), game)
            self._save(existing)
            self._selected_id = game["id"]
            self.changed.emit()
            if self.catalogReady: self.findLink("")
        except ValueError:
            self._status = "empty_name"
            self.changed.emit()

    @Slot(str)
    def findLink(self, query):
        game = self.selected
        if not game or self._busy: return
        identity = game["id"]
        def work(cancel):
            tool = self.ludusavi()
            tool.configure(self._games)
            return tool.match(game, query or None, cancel)
        def completed(result):
            self._candidates = result["candidates"]
            if result["automatic"] and not game.get("title"):
                self._bind(identity, result["automatic"], "automatic")
                self._status = "linked"
            else:
                self._status = "ambiguous" if self._candidates else "no_match"
                self.showCandidates.emit()
        self._job(work, completed)

    def _bind(self, identity, title, binding):
        game = next(g.copy() for g in self._games if g["id"] == identity)
        game.update(title=title, binding=binding)
        game.pop("manual_path", None)
        self._results.pop(identity, None)
        self._save(game)

    @Slot(str)
    def bindTitle(self, title):
        if self._busy or title not in self._candidates: return
        self._bind(self._selected_id, title, "manual")
        self._status = "linked"
        self.changed.emit()

    @Slot()
    def scan(self):
        game = self.selected
        if not game or self._busy: return
        identity = game["id"]
        def work(cancel):
            if game.get("manual_path"):
                return {"scan": scan_manual(game["manual_path"], cancel)}
            tool = self.ludusavi()
            tool.configure(self._games)
            if not game.get("title"):
                match = tool.match(game, cancel=cancel)
                if not match["automatic"]: return {"match": match}
                game["title"] = match["automatic"]
                game["binding"] = "automatic"
                tool.configure([g if g["id"] != identity else game for g in self._games])
            return {"scan": tool.scan(game, cancel), "title": game["title"], "binding": game.get("binding", "manual")}
        def completed(result):
            if "match" in result:
                self._candidates = result["match"]["candidates"]
                self._status = "ambiguous" if self._candidates else "no_match"
                self.showCandidates.emit()
            else:
                if result.get("title"): self._bind(identity, result["title"], result["binding"])
                self._results[identity] = result["scan"]
                self._status = result["scan"]["state"]
        self._job(work, completed)

    @Slot()
    def updateCatalog(self):
        self._job(lambda cancel: self.ludusavi().update_catalog(cancel), lambda count: None)

    @Slot(str)
    def browse(self, value):
        path = Path(value).expanduser()
        try:
            if not path.is_absolute() or not path.is_dir(): raise ValueError()
            folders = [{"name": p.name, "path": str(p)} for p in sorted(path.iterdir(), key=lambda p: p.name.casefold())
                       if p.is_dir() and not p.is_symlink()]
            self._folder_path, self._folders = str(path), folders
        except (OSError, ValueError):
            self._status = "invalid_directory"
        self.changed.emit()

    @Slot()
    def browseParent(self): self.browse(str(Path(self._folder_path).parent))

    @Slot(str)
    def useFolder(self, mode):
        if self._busy: return
        path = Path(self._folder_path)
        if mode == "root":
            if not (path / "steamapps").is_dir():
                self._status = "invalid_steam_root"
            else:
                roots = set(self.store.setting("roots", []))
                roots.add(str(path))
                self.store.set_setting("roots", sorted(roots))
                self.discoverGames()
        elif self.selected:
            game = next(g.copy() for g in self._games if g["id"] == self._selected_id)
            if mode == "prefix" and not (path / "drive_c").is_dir():
                self._status = "invalid_prefix"
            else:
                key = {"prefix": "prefix_override", "install": "install", "folder": "manual_path"}.get(mode)
                if key:
                    game[key] = str(path)
                    self._results.pop(game["id"], None)
                    self._save(game)
                    self._status = "done"
        self.changed.emit()

    @Slot()
    def checkUpdates(self):
        def completed(release):
            self._release = release
            self._update_text = "update_available" if release else "up_to_date"
            if release and self.autoInstall and (installation_dir() / "current").is_symlink():
                QTimer.singleShot(0, self.installUpdate)
        self._job(lambda cancel: updates.check_updates(), completed)

    @Slot()
    def installUpdate(self):
        if not self._release or self._pending_restart: return
        if not (installation_dir() / "current").is_symlink():
            self._status = "installed_only"
            self.changed.emit()
            return
        def completed(result):
            self._pending_restart = True
            self._update_text = "update_ready"
        self._job(lambda cancel: updates.install_update(self._release, cancel=cancel), completed)

    @Slot()
    def rollback(self):
        def completed(result):
            self._pending_restart = True
            self._update_text = "rollback_ready"
        self._job(lambda cancel: updates.rollback(), completed)

    def startup(self):
        try:
            self.ludusavi()  # Seed the isolated catalog from the release, without network.
        except RuntimeError:
            self._status = "ludusavi_missing"
        self.discoverGames()
        if self.network and self.autoCheck:
            timer = QTimer(self)
            timer.setInterval(500)
            def attempt():
                if not self._busy:
                    timer.stop()
                    self.checkUpdates()
            timer.timeout.connect(attempt)
            timer.start()
