"""Graphical, offline, per-user installation from the bundled release payload."""
from __future__ import annotations

import json
import fcntl
import locale
import os
from pathlib import Path
import shutil
import subprocess
import threading

from PySide6.QtCore import QObject, Signal, Qt, QUrl
from PySide6.QtGui import QIcon, QDesktopServices
from PySide6.QtWidgets import (QApplication, QDialog, QLabel, QPushButton, QVBoxLayout,
                              QHBoxLayout, QComboBox, QProgressBar)

from . import __version__
from .state import data_dir
from .updates import (REPOSITORY, install_package, health_check, create_launchers,
                      version_tuple)

TEXT = {
    'title': ('Instalar SaveOrbit', 'Install SaveOrbit'),
    'intro': ('Encuentra tus partidas desde Steam y Big Picture.', 'Find your game saves from Steam and Big Picture.'),
    'details': ('Se instalará para tu usuario, sin administrador. Tus ajustes y partidas se conservan. Incluye todas las dependencias y funciona sin conexión.', 'Installs for your user, without administrator access. Your settings and saves are preserved. All dependencies are included; installation works offline.'),
    'install': ('Instalar', 'Install'),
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


def install_for_user(source: Path, base=None, home=None, validate=health_check):
    base = (base or data_dir()).resolve()
    base.mkdir(parents=True, exist_ok=True)
    with (base / '.instance.lock').open('a') as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as error:
            raise RuntimeError('app_running') from error
        return _install_for_user(source, base, home, validate)


def _install_for_user(source: Path, base=None, home=None, validate=health_check):
    source = source.resolve()
    base = (base or data_dir()).resolve()
    home = home or Path.home()
    metadata = json.loads((source / 'release.json').read_text())
    version_tuple(metadata['version'])
    if metadata.get('repository') != REPOSITORY:
        raise ValueError('wrong_repository')
    # Check user-owned entry points before changing an existing installation.
    launcher = base / 'launch.sh'
    shortcut = home / '.local/bin/saveorbit'
    if shortcut.exists() or shortcut.is_symlink():
        if not shortcut.is_symlink() or shortcut.resolve() != launcher:
            raise RuntimeError('launcher_path_in_use')
    desktop = Path(os.environ.get('XDG_DATA_HOME', home / '.local/share')) / 'applications/SaveOrbit.desktop'
    if desktop.exists() and str(launcher) not in desktop.read_text():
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
    return create_launchers(base, home)


def launch_installed(launcher):
    environment = dict(os.environ)
    environment['PYINSTALLER_RESET_ENVIRONMENT'] = '1'
    # Do not keep libraries or mount paths from the temporary AppImage process.
    original = environment.pop('LD_LIBRARY_PATH_ORIG', None)
    if original:
        environment['LD_LIBRARY_PATH'] = original
    else:
        environment.pop('LD_LIBRARY_PATH', None)
    for name in ('APPIMAGE', 'APPDIR'):
        environment.pop(name, None)
    return subprocess.Popen([str(launcher)], env=environment, start_new_session=True)


class InstallSignals(QObject):
    finished = Signal(object, object)


class InstallerWindow(QDialog):
    def __init__(self, source, install=install_for_user):
        super().__init__()
        self.source, self.install = Path(source), install
        self.language = 'es' if (locale.getlocale()[0] or '').startswith('es') else 'en'
        self.busy = False
        self.launcher = None
        self.error_code = ''
        self.setMinimumSize(700, 610)
        self.resize(820, 700)
        self.setWindowIcon(QIcon(str(Path(__file__).parent / 'logo.svg')))
        self.setStyleSheet('''QDialog {background:#0B1020;color:#F4F7FF;} QLabel {color:#F4F7FF;font-size:21px;}
            QPushButton,QComboBox {font-size:21px;min-height:54px;padding:0 18px;border:1px solid #34435E;border-radius:10px;background:#151E32;color:#F4F7FF;}
            QPushButton:focus,QComboBox:focus {border:3px solid #00CDEB;}
            QPushButton:disabled {color:#B8C4D9;}
            QPushButton#installButton {background:#00CDEB;color:#071421;font-weight:bold;}
            QPushButton#installButton:focus {border:3px solid white;}
            QProgressBar {border:1px solid #34435E;border-radius:6px;background:#151E32;min-height:16px;}
            QProgressBar::chunk {background:#00CDEB;}''')
        layout = QVBoxLayout(self)
        layout.setContentsMargins(32, 28, 32, 28)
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
        self.destination = QLabel(str(data_dir()))
        self.destination.setTextFormat(Qt.PlainText)
        self.destination.setTextInteractionFlags(Qt.TextSelectableByMouse | Qt.TextSelectableByKeyboard)
        self.destination.setWordWrap(True)
        self.destination.setStyleSheet('color:#B8C4D9;font-size:17px;')
        layout.addWidget(self.destination)
        layout.addWidget(self.status)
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
        layout.addLayout(buttons)
        self.signals = InstallSignals(self)
        self.signals.finished.connect(self.completed)
        self.refresh()
        self.action.setFocus()

    def isActive(self):
        return self.isActiveWindow()

    def tr_text(self, key):
        return TEXT[key][0 if self.language == 'es' else 1]

    def change_language(self, index):
        self.language = 'es' if index == 0 else 'en'
        self.refresh()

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
        self.steam.setText(self.tr_text('steam'))
        self.update_label.setText(self.tr_text('updates'))
        self.path_label.setText(str(self.launcher) if self.launcher else '')
        self.progress.setVisible(self.busy)
        self.details.setVisible(not bool(self.launcher))
        self.destination.setVisible(not bool(self.launcher))
        self.status.setText(self.tr_text('installing' if self.busy else self.error_code if self.error_code in TEXT else 'error') if self.busy or self.error_code else self.tr_text('success') if self.launcher else '')

    def activate(self):
        if self.launcher:
            try:
                launch_installed(self.launcher)
                self.close()
            except OSError:
                self.error_code = 'launch_error'
                self.refresh()
            return
        if self.busy: return
        self.busy = True
        self.error_code = ''
        self.refresh()
        def work():
            try:
                self.signals.finished.emit(self.install(self.source), None)
            except Exception as error:
                self.signals.finished.emit(None, error)
        threading.Thread(target=work, daemon=True).start()

    def completed(self, launcher, error):
        self.busy = False
        if error:
            self.error_code = str(error)
        else:
            self.launcher = Path(launcher)
        self.refresh()
        self.action.setFocus()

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
