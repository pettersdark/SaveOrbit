"""Graphical, offline, per-user installation from the bundled release payload."""
from __future__ import annotations

import json
import errno
from contextlib import ExitStack
import tempfile
import fcntl
import locale
import os
from pathlib import Path
import shutil
import subprocess
import threading
import time
import sys

from PySide6.QtCore import QObject, Signal, Qt, QUrl
from PySide6.QtGui import QIcon, QDesktopServices
from PySide6.QtWidgets import (QApplication, QDialog, QLabel, QPushButton, QVBoxLayout,
                              QHBoxLayout, QComboBox, QProgressBar, QLineEdit, QFileDialog, QPlainTextEdit, QScrollArea, QWidget)

from . import __version__
from .state import installation_dir, launcher_installation, managed_installation
from .updates import (REPOSITORY, install_package, health_check, create_launchers,
                      version_tuple, desktop_exec_line)

TEXT = {
    'title': ('Instalar SaveOrbit', 'Install SaveOrbit'),
    'intro': ('Encuentra tus partidas desde Steam y Big Picture.', 'Find your game saves from Steam and Big Picture.'),
    'details': ('Se instalará para tu usuario, sin administrador. Tus ajustes y partidas se conservan. Incluye todas las dependencias y funciona sin conexión.', 'Installs for your user, without administrator access. Your settings and saves are preserved. All dependencies are included; installation works offline.'),
    'destination': ('Carpeta de instalación', 'Installation folder'),
    'choose_destination': ('Elegir carpeta…', 'Choose folder…'),
    'destination_not_writable': ('No se puede escribir en esta carpeta. Elige otra ubicación de tu usuario.', 'This folder is not writable. Choose another location owned by your user.'),
    'destination_not_executable': ('Esta ubicación no permite ejecutar programas o crear enlaces. Elige otra carpeta o unidad compatible con Linux.', 'This location does not allow running programs or creating links. Choose another Linux-compatible folder or drive.'),
    'destination_not_empty': ('Elige una carpeta vacía o una instalación existente de SaveOrbit.', 'Choose an empty folder or an existing SaveOrbit installation.'),
    'invalid_destination': ('Introduce una ruta absoluta y fuera del instalador, por ejemplo ~/Aplicaciones/SaveOrbit.', 'Enter an absolute path outside the installer, for example ~/Applications/SaveOrbit.'),
    'details_button': ('Mostrar detalles del error', 'Show error details'),
    'steam_changed': ('Si cambiaste de carpeta, actualiza también el acceso de Steam con la ruta que aparece aquí.', 'If you changed folders, update the Steam shortcut using the path shown here.'),
    'install': ('Instalar', 'Install'),
    'opening': ('Abriendo SaveOrbit…', 'Opening SaveOrbit…'),
    'installing': ('Instalando y comprobando el arranque…', 'Installing and checking startup…'),
    'success': ('SaveOrbit está instalado', 'SaveOrbit is installed'),
    'open': ('Abrir SaveOrbit', 'Open SaveOrbit'),
    'close': ('Cerrar', 'Close'),
    'steam': ('Para Big Picture, añade este acceso a Steam como juego externo. No fuerces Proton:', 'For Big Picture, add this launcher to Steam as a non-Steam game. Do not force Proton:'),
    'folder': ('Abrir carpeta del acceso', 'Open launcher folder'),
    'error': ('No se pudo completar la instalación. Puedes volver a intentarlo; no se han borrado tus datos.', 'Installation could not be completed. You can retry; your data has not been deleted.'),
    'launcher_path_in_use': ('Ya existe un acceso ajeno a SaveOrbit en el destino. No se ha sobrescrito.', 'An unrelated launcher already occupies the destination. It has not been overwritten.'),
    'newer_version_installed': ('Ya tienes una versión posterior. Usa el acceso existente o el actualizador integrado.', 'A newer version is already installed. Use the existing launcher or the built-in updater.'),
    'package_health_failed': ('El paquete no ha superado la prueba de arranque. Se conserva la instalación anterior.', 'The package failed its startup check. The previous installation is kept.'),
    'no_space': ('No hay suficiente espacio libre para instalar el paquete.', 'There is not enough free disk space to install this package.'),
    'updates': ('Las siguientes versiones se instalan desde Actualizaciones, dentro de SaveOrbit.', 'Future versions can be installed from Updates inside SaveOrbit.'),
    'app_running': ('Cierra SaveOrbit antes de instalar esta versión.', 'Close SaveOrbit before installing this version.'),
    'launch_error': ('No se pudo abrir SaveOrbit. Puedes usar el acceso del menú de aplicaciones.', 'Could not open SaveOrbit. You can use the application menu launcher.'),
}


def validate_destination(source, base):
    raw = Path(base).expanduser()
    if not raw.is_absolute():
        raise ValueError('invalid_destination')
    source, base = Path(source).resolve(), raw.resolve()
    if base == Path('/') or base.is_relative_to(source) or source.is_relative_to(base):
        raise ValueError('invalid_destination')
    if base.exists() and not base.is_dir():
        raise ValueError('invalid_destination')
    if base.exists() and not managed_installation(base):
        allowed = {'.instance.lock', '.install.lock', 'releases'}
        if any(p.name not in allowed for p in base.iterdir()):
            raise ValueError('destination_not_empty')
        releases = base / 'releases'
        if releases.exists() and any(releases.iterdir()):
            raise ValueError('destination_not_empty')
    try:
        base.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(prefix='.saveorbit-check-', dir=base) as temporary:
            folder = Path(temporary)
            probe = folder / 'execute-check'
            probe.write_text('#!/bin/sh\nexit 0\n')
            probe.chmod(0o700)
            link = folder / 'link-check'
            try:
                link.symlink_to(probe)
                subprocess.run([str(link)], check=True, timeout=5, capture_output=True)
            except OSError as error:
                raise RuntimeError('destination_not_executable') from error
    except OSError as error:
        if error.errno in (errno.EACCES, errno.EPERM, errno.EROFS):
            raise RuntimeError('destination_not_writable') from error
        raise
    return base


def install_for_user(source: Path, base=None, home=None, validate=health_check):
    base = validate_destination(source, base if base is not None else installation_dir(home=home))
    previous_base = launcher_installation(home)
    # A previous installation may still be running in a different location.
    roots = {base}
    if previous_base: roots.add(previous_base)
    with ExitStack() as stack:
        for root in sorted(roots):
            path = root / '.instance.lock'
            mode = 'r' if path.exists() else 'a'
            lock = stack.enter_context(path.open(mode))
            try:
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError as error:
                raise RuntimeError('app_running') from error
        return _install_for_user(source, base, home, validate, previous_base)


def _install_for_user(source: Path, base=None, home=None, validate=health_check, previous_base=None):
    source = source.resolve()
    base = (base or installation_dir(home=home)).resolve()
    home = home or Path.home()
    metadata = json.loads((source / 'release.json').read_text())
    version_tuple(metadata['version'])
    if metadata.get('repository') != REPOSITORY:
        raise ValueError('wrong_repository')
    # Check user-owned entry points before changing an existing installation.
    launcher = base / 'launch.sh'
    shortcut = home / '.local/bin/saveorbit'
    if shortcut.exists() or shortcut.is_symlink():
        allowed_launchers = {launcher}
        if previous_base: allowed_launchers.add(previous_base / 'launch.sh')
        if not shortcut.is_symlink() or shortcut.resolve() not in allowed_launchers:
            raise RuntimeError('launcher_path_in_use')
    desktop = Path(os.environ.get('XDG_DATA_HOME', home / '.local/share')) / 'applications/SaveOrbit.desktop'
    if desktop.exists() and not any(desktop_exec_line(path) in desktop.read_text().splitlines() for path in (launcher, (previous_base or base) / 'launch.sh')):
        raise RuntimeError('launcher_path_in_use')
    current = base / 'current'
    if current.is_symlink() and (current / 'release.json').is_file():
        installed = json.loads((current / 'release.json').read_text())
        if version_tuple(installed['version']) > version_tuple(metadata['version']):
            raise RuntimeError('newer_version_installed')
    base.mkdir(parents=True, exist_ok=True)
    target = base / 'releases' / metadata['version']
    if target.exists():
        # Reopening the installer repairs shortcuts without replacing working files.
        if not current.is_symlink() or current.resolve() != target.resolve():
            raise RuntimeError('version_already_installed')
        validate(target)
    else:
        needed = sum(p.stat().st_size for p in source.rglob('*') if p.is_file())
        if shutil.disk_usage(base).free < needed + 100 * 1024 * 1024:
            raise RuntimeError('no_space')
        install_package(source, base, validate=validate)
    temp_icon = base / 'icon.pending.svg'
    shutil.copyfile(Path(__file__).parent / 'logo.svg', temp_icon)
    temp_icon.replace(base / 'icon.svg')
    return create_launchers(base, home, previous_base=previous_base)


class LaunchError(RuntimeError):
    def __init__(self, details):
        super().__init__('launch_error')
        self.details = details[-12000:]


def launch_installed(launcher, wait=False, timeout=30):
    launcher = Path(launcher).resolve()
    environment = dict(os.environ)
    environment['PYINSTALLER_RESET_ENVIRONMENT'] = '1'
    original = environment.pop('LD_LIBRARY_PATH_ORIG', None)
    if original:
        environment['LD_LIBRARY_PATH'] = original
    else:
        environment.pop('LD_LIBRARY_PATH', None)
    temporary_roots = [environment.get('APPDIR'), getattr(sys, '_MEIPASS', None)]
    for name in ('QT_PLUGIN_PATH', 'QT_QPA_PLATFORM_PLUGIN_PATH', 'QML2_IMPORT_PATH', 'QML_IMPORT_PATH'):
        entries = environment.get(name, '').split(os.pathsep)
        kept = [entry for entry in entries if entry and not any(root and (entry == str(root) or entry.startswith(str(root) + '/')) for root in temporary_roots)]
        if kept: environment[name] = os.pathsep.join(kept)
        else: environment.pop(name, None)
    for name in ('APPIMAGE', 'APPDIR'):
        environment.pop(name, None)
    # An AppImage may unmount its working directory when the installer exits.
    options = dict(env=environment, cwd=str(launcher.parent), start_new_session=True)
    if not wait:
        return subprocess.Popen([str(launcher)], **options)
    with tempfile.TemporaryDirectory(prefix='saveorbit-launch-') as temporary:
        folder = Path(temporary)
        ready = folder / 'ready'
        with (folder / 'startup.log').open('w+b') as log:
            process = subprocess.Popen([str(launcher), '--ready-file', str(ready)], stdout=log, stderr=log, **options)
            deadline = time.monotonic() + timeout
            while time.monotonic() < deadline:
                if ready.exists() and process.poll() is None:
                    return process
                if process.poll() is not None:
                    break
                time.sleep(0.05)
            if process.poll() is None:
                process.terminate()
                try: process.wait(timeout=3)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait()
            log.seek(0, os.SEEK_END)
            size = log.tell()
            log.seek(max(0, size - 12000))
            details = log.read().decode('utf-8', errors='replace')
            raise LaunchError(details or 'SaveOrbit did not display its first frame before the startup timeout.')


class InstallSignals(QObject):
    finished = Signal(object, object)
    launched = Signal(object)


class InstallerWindow(QDialog):
    def __init__(self, source, install=install_for_user):
        super().__init__()
        self.source, self.install = Path(source), install
        self.language = 'es' if (locale.getlocale()[0] or '').startswith('es') else 'en'
        self.busy = False
        self.opening = False
        self.launcher = None
        self.error_code = ''
        self.error_details = ''
        self.setMinimumSize(700, 610)
        self.resize(820, 700)
        self.setWindowIcon(QIcon(str(Path(__file__).parent / 'logo.svg')))
        self.setStyleSheet('''QDialog,QWidget#installerContent {background:#0B1020;color:#F4F7FF;} QScrollArea {border:none;background:#0B1020;} QLabel {color:#F4F7FF;font-size:21px;}
            QPushButton,QComboBox,QLineEdit {font-size:21px;min-height:54px;padding:0 18px;border:1px solid #34435E;border-radius:10px;background:#151E32;color:#F4F7FF;}
            QPushButton:focus,QComboBox:focus {border:3px solid #00CDEB;}
            QPushButton:disabled {color:#B8C4D9;}
            QPushButton#installButton {background:#00CDEB;color:#071421;font-weight:bold;}
            QPushButton#installButton:focus {border:3px solid white;}
            QProgressBar {border:1px solid #34435E;border-radius:6px;background:#151E32;min-height:16px;}
            QProgressBar::chunk {background:#00CDEB;}''')
        outer = QVBoxLayout(self)
        outer.setContentsMargins(16, 16, 16, 16)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        container = QWidget()
        container.setObjectName('installerContent')
        layout = QVBoxLayout(container)
        scroll.setWidget(container)
        outer.addWidget(scroll, 1)
        layout.setContentsMargins(16, 12, 16, 12)
        layout.setSpacing(16)
        header = QHBoxLayout()
        logo = QLabel()
        logo.setPixmap(QIcon(str(Path(__file__).parent / 'logo.svg')).pixmap(64, 64))
        header.addWidget(logo)
        title = QLabel(f'SaveOrbit <span style="color:#00CDEB">{__version__}</span>')
        title.setStyleSheet('font-size:34px;font-weight:bold;')
        header.addWidget(title, 1)
        self.languages = QComboBox()
        self.languages.addItems(['Español', 'English'])
        self.languages.setCurrentIndex(0 if self.language == 'es' else 1)
        self.languages.currentIndexChanged.connect(self.change_language)
        header.addWidget(self.languages)
        layout.addLayout(header)
        self.intro, self.details, self.status, self.steam, self.update_label = [QLabel() for _ in range(5)]
        for item in (self.intro, self.details, self.status, self.steam, self.update_label):
            item.setWordWrap(True)
        layout.addWidget(self.intro)
        layout.addWidget(self.details)
        self.destination_label = QLabel()
        layout.addWidget(self.destination_label)
        destination_row = QHBoxLayout()
        self.destination = QLineEdit(str(installation_dir()))
        self.destination.setAccessibleName('Installation folder / Carpeta de instalación')
        destination_row.addWidget(self.destination, 1)
        self.choose_button = QPushButton()
        self.choose_button.clicked.connect(self.choose_destination)
        destination_row.addWidget(self.choose_button)
        layout.addLayout(destination_row)
        layout.addWidget(self.status)
        self.error_button = QPushButton()
        self.error_button.clicked.connect(lambda: self.error_view.setVisible(not self.error_view.isVisible()))
        layout.addWidget(self.error_button)
        self.error_view = QPlainTextEdit()
        self.error_view.setReadOnly(True)
        self.error_view.setMaximumHeight(130)
        layout.addWidget(self.error_view)
        self.progress = QProgressBar()
        self.progress.setRange(0, 0)
        self.progress.hide()
        layout.addWidget(self.progress)
        layout.addWidget(self.steam)
        self.path_label = QLabel()
        self.path_label.setTextFormat(Qt.PlainText)
        self.path_label.setWordWrap(True)
        self.path_label.setTextInteractionFlags(Qt.TextSelectableByMouse | Qt.TextSelectableByKeyboard)
        self.path_label.setStyleSheet('color:#00CDEB;font-size:18px;')
        layout.addWidget(self.path_label)
        layout.addWidget(self.update_label)
        layout.addStretch()
        buttons = QHBoxLayout()
        self.action = QPushButton()
        self.action.setObjectName('installButton')
        self.action.clicked.connect(self.activate)
        buttons.addWidget(self.action)
        self.folder_button = QPushButton()
        self.folder_button.clicked.connect(lambda: QDesktopServices.openUrl(QUrl.fromLocalFile(str(self.launcher.parent))))
        buttons.addWidget(self.folder_button)
        self.close_button = QPushButton()
        self.close_button.clicked.connect(self.close)
        buttons.addWidget(self.close_button)
        outer.addLayout(buttons)
        self.signals = InstallSignals(self)
        self.signals.finished.connect(self.completed)
        self.signals.launched.connect(self.launch_completed)
        self.refresh()
        self.action.setFocus()

    def isActive(self):
        return self.isActiveWindow()

    def tr_text(self, key):
        return TEXT[key][0 if self.language == 'es' else 1]

    def change_language(self, index):
        self.language = 'es' if index == 0 else 'en'
        self.refresh()

    def choose_destination(self):
        folder = QFileDialog.getExistingDirectory(self, self.tr_text('choose_destination'), self.destination.text())
        if folder:
            target = Path(folder)
            if target.name.casefold() != 'saveorbit': target = target / 'SaveOrbit'
            self.destination.setText(str(target))

    def refresh(self):
        self.setWindowTitle(self.tr_text('title'))
        self.intro.setText(self.tr_text('intro'))
        self.details.setText(self.tr_text('details'))
        self.action.setText(self.tr_text('open' if self.launcher else 'install'))
        self.action.setEnabled(not self.busy)
        self.close_button.setText(self.tr_text('close'))
        self.close_button.setEnabled(not self.busy)
        self.folder_button.setText(self.tr_text('folder'))
        self.folder_button.setVisible(bool(self.launcher))
        self.steam.setVisible(bool(self.launcher))
        self.steam.setText(self.tr_text('steam') + '\n' + self.tr_text('steam_changed'))
        self.update_label.setText(self.tr_text('updates'))
        self.path_label.setText(str(self.launcher) if self.launcher else '')
        self.progress.setVisible(self.busy)
        self.details.setVisible(not bool(self.launcher))
        self.destination.setVisible(not bool(self.launcher))
        self.destination.setEnabled(not self.busy)
        self.destination_label.setText(self.tr_text('destination'))
        self.destination_label.setVisible(not bool(self.launcher))
        self.choose_button.setText(self.tr_text('choose_destination'))
        self.choose_button.setVisible(not bool(self.launcher))
        self.choose_button.setEnabled(not self.busy)
        self.error_button.setText(self.tr_text('details_button'))
        self.error_button.setVisible(bool(self.error_details))
        self.error_view.setPlainText(self.error_details)
        self.error_view.hide()
        self.status.setText(self.tr_text(('opening' if self.opening else 'installing') if self.busy else self.error_code if self.error_code in TEXT else 'error') if self.busy or self.error_code else self.tr_text('success') if self.launcher else '')

    def activate(self):
        if self.busy: return
        if self.launcher:
            self.busy = self.opening = True
            self.error_code = self.error_details = ''
            self.refresh()
            def open_app():
                try:
                    launch_installed(self.launcher, wait=True)
                    self.signals.launched.emit(None)
                except Exception as error:
                    self.signals.launched.emit(error)
            threading.Thread(target=open_app, daemon=True).start()
            return
        if self.busy: return
        selected = Path(self.destination.text()).expanduser()
        if not selected.is_absolute():
            self.error_code = 'invalid_destination'
            self.refresh()
            return
        self.busy = True
        self.error_code = ''
        self.error_details = ''
        self.refresh()
        def work():
            try:
                self.signals.finished.emit(self.install(self.source, base=selected), None)
            except Exception as error:
                self.signals.finished.emit(None, error)
        threading.Thread(target=work, daemon=True).start()

    def completed(self, launcher, error):
        self.busy = False
        if error:
            self.error_code = str(error)
            if isinstance(error, OSError):
                if error.errno in (errno.EACCES, errno.EPERM, errno.EROFS): self.error_code = 'destination_not_writable'
                if error.errno == errno.ENOSPC: self.error_code = 'no_space'
            self.error_details = getattr(error, 'details', str(error))
        else:
            self.launcher = Path(launcher)
        self.refresh()
        self.action.setFocus()

    def launch_completed(self, error):
        self.busy = self.opening = False
        if error:
            self.error_code = 'launch_error'
            self.error_details = getattr(error, 'details', str(error))
            self.refresh()
        else:
            self.close()

    def reject(self):
        if not self.busy:
            super().reject()

    def closeEvent(self, event):
        if self.busy:
            event.ignore()
        else:
            event.accept()


def run_installer(source, screenshot=None):
    app = QApplication.instance() or QApplication([])
    window = InstallerWindow(source)
    from .input import Gamepad
    gamepad = Gamepad(window)
    window.show()
    if screenshot:
        from PySide6.QtCore import QTimer
        def capture():
            window.grab().save(str(screenshot))
            app.exit(0)
        QTimer.singleShot(400, capture)
    return app.exec()
