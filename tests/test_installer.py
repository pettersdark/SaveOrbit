import os
os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')

from pathlib import Path
import json
import subprocess

import pytest
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import Qt
from PySide6.QtTest import QTest

from saveorbit import installer, updates
from saveorbit.state import Store


def package(root, version):
    root.mkdir()
    (root / 'release.json').write_text(json.dumps({'version': version, 'repository': updates.REPOSITORY}))
    binary = root / 'SaveOrbit'
    binary.write_text(f'#!/bin/sh\nif [ "${{1:-}}" = "--version" ]; then echo {version}; fi\nexit 0\n')
    binary.chmod(0o755)
    return root


def test_graphical_install_upgrades_and_preserves_settings_and_repeat_install(tmp_path, monkeypatch):
    home, base = tmp_path / 'user', tmp_path / 'data/saveorbit'
    monkeypatch.setenv('XDG_DATA_HOME', str(tmp_path / 'data'))
    store = Store(tmp_path / 'config')
    store.set_setting('language', 'es')
    old = package(tmp_path / 'old', '0.1.0')
    installer.install_for_user(old, base, home)
    new = package(tmp_path / 'new', '0.1.1')
    launcher = installer.install_for_user(new, base, home)
    assert (base / 'current').resolve().name == '0.1.1'
    assert (base / 'previous').resolve().name == '0.1.0'
    assert store.setting('language') == 'es'
    assert installer.install_for_user(new, base, home) == launcher
    assert (home / '.local/bin/saveorbit').is_symlink()
    assert (tmp_path / 'data/applications/SaveOrbit.desktop').is_file()


def test_existing_unrelated_launcher_is_not_overwritten_or_activated(tmp_path, monkeypatch):
    home, base = tmp_path / 'user', tmp_path / 'installed'
    monkeypatch.setenv('XDG_DATA_HOME', str(tmp_path / 'data'))
    path = home / '.local/bin/saveorbit'
    path.parent.mkdir(parents=True)
    path.write_text('user launcher')
    with pytest.raises(RuntimeError, match='launcher_path_in_use'):
        installer.install_for_user(package(tmp_path / 'package', '0.1.1'), base, home)
    assert path.read_text() == 'user launcher'
    assert not (base / 'current').exists()


def test_rejects_accidental_downgrade(tmp_path, monkeypatch):
    monkeypatch.setenv('XDG_DATA_HOME', str(tmp_path / 'data'))
    home, base = tmp_path / 'user', tmp_path / 'installed'
    installer.install_for_user(package(tmp_path / 'new', '0.1.1'), base, home)
    with pytest.raises(RuntimeError, match='newer_version_installed'):
        installer.install_for_user(package(tmp_path / 'old', '0.1.0'), base, home)
    assert (base / 'current').resolve().name == '0.1.1'


def test_launched_app_does_not_inherit_temporary_appimage_libraries(monkeypatch):
    monkeypatch.setenv('LD_LIBRARY_PATH', '/temporary/appimage')
    monkeypatch.setenv('LD_LIBRARY_PATH_ORIG', '/original/libraries')
    monkeypatch.setenv('APPDIR', '/temporary/mount')
    captured = {}
    def popen(command, **kwargs): captured.update(kwargs)
    monkeypatch.setattr(subprocess, 'Popen', popen)
    installer.launch_installed(Path('/user/launch.sh'))
    assert captured['env']['LD_LIBRARY_PATH'] == '/original/libraries'
    assert captured['env']['PYINSTALLER_RESET_ENVIRONMENT'] == '1'
    assert 'APPDIR' not in captured['env']


def test_installer_languages_progress_and_completion(tmp_path):
    app = QApplication.instance() or QApplication([])
    window = installer.InstallerWindow(tmp_path, install=lambda source: tmp_path / 'launch.sh')
    window.show()
    window.languages.setCurrentIndex(0)
    assert window.action.text() == 'Instalar'
    window.languages.setCurrentIndex(1)
    assert window.action.text() == 'Install'
    QTest.mouseClick(window.action, Qt.LeftButton)
    for _ in range(100):
        app.processEvents()
        if not window.busy: break
        QTest.qWait(10)
    assert window.launcher == tmp_path / 'launch.sh'
    assert window.status.text() == 'SaveOrbit is installed'
    assert window.action.text() == 'Open SaveOrbit'
    window.close()


def test_installer_refuses_to_replace_a_running_application(tmp_path, monkeypatch):
    import fcntl
    monkeypatch.setenv('XDG_DATA_HOME', str(tmp_path / 'data'))
    base = tmp_path / 'installed'
    base.mkdir()
    with (base / '.instance.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        with pytest.raises(RuntimeError, match='app_running'):
            installer.install_for_user(package(tmp_path / 'package', '0.1.1'), base, tmp_path / 'user')
    assert not (base / 'current').exists()


def test_escape_does_not_interrupt_installation(tmp_path):
    app = QApplication.instance() or QApplication([])
    window = installer.InstallerWindow(tmp_path)
    window.show()
    window.busy = True
    QTest.keyClick(window, Qt.Key_Escape)
    assert window.isVisible()
    window.close()
    assert window.isVisible()
    window.busy = False
    window.close()
