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
    assert captured['cwd'] == '/user'


def test_installer_languages_progress_and_completion(tmp_path):
    app = QApplication.instance() or QApplication([])
    window = installer.InstallerWindow(tmp_path, install=lambda source, base: tmp_path / 'launch.sh')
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


def test_change_installation_folder_and_remember_location(tmp_path, monkeypatch):
    from saveorbit.state import installation_dir
    home = tmp_path / 'home'
    monkeypatch.setenv('XDG_DATA_HOME', str(tmp_path / 'xdg'))
    old, custom = tmp_path / 'old', tmp_path / 'Games $cache and saves'
    installer.install_for_user(package(tmp_path / 'first', '0.1.1'), old, home)
    original_files = (old / 'current/SaveOrbit').read_bytes()
    launcher = installer.install_for_user(package(tmp_path / 'second', '0.1.2'), custom, home)
    assert launcher == custom / 'launch.sh'
    assert (home / '.local/bin/saveorbit').resolve() == launcher
    assert installation_dir(home=home) == custom
    assert (old / 'current/SaveOrbit').read_bytes() == original_files
    assert subprocess.run([str(launcher), '--version'], capture_output=True, text=True).stdout.strip() == '0.1.2'
    # Escaped desktop paths must still be recognized when reopening the installer.
    assert installer.install_for_user(tmp_path / 'second', custom, home) == launcher


def test_folder_chooser_is_used_for_installation(tmp_path, monkeypatch):
    app = QApplication.instance() or QApplication([])
    captured = {}
    def install(source, base):
        captured['base'] = base
        return base / 'launch.sh'
    monkeypatch.setattr(installer.QFileDialog, 'getExistingDirectory', lambda *args: str(tmp_path / 'Applications'))
    window = installer.InstallerWindow(tmp_path / 'payload', install=install)
    window.show()
    QTest.mouseClick(window.choose_button, Qt.LeftButton)
    assert window.destination.text() == str(tmp_path / 'Applications/SaveOrbit')
    QTest.mouseClick(window.action, Qt.LeftButton)
    for _ in range(100):
        app.processEvents()
        if not window.busy: break
        QTest.qWait(10)
    assert captured['base'] == tmp_path / 'Applications/SaveOrbit'
    assert window.launcher == captured['base'] / 'launch.sh'
    window.close()


def test_destination_rejects_unrelated_files_and_source_overlap(tmp_path):
    source = package(tmp_path / 'source', '0.1.2')
    target = tmp_path / 'user-files'
    target.mkdir()
    (target / 'keep.txt').write_text('preserve')
    with pytest.raises(ValueError, match='destination_not_empty'):
        installer.validate_destination(source, target)
    assert (target / 'keep.txt').read_text() == 'preserve'
    with pytest.raises(ValueError, match='invalid_destination'):
        installer.validate_destination(source, source / 'nested')


def test_destination_permission_error_is_actionable(tmp_path):
    import errno
    from unittest.mock import patch
    with patch.object(installer.tempfile, 'TemporaryDirectory', side_effect=PermissionError(errno.EROFS, 'Read-only filesystem')):
        with pytest.raises(RuntimeError, match='destination_not_writable'):
            installer.validate_destination(tmp_path / 'source', tmp_path / 'target')


def test_noexec_destination_fails_before_copying(tmp_path, monkeypatch):
    import errno
    def denied(*args, **kwargs): raise PermissionError(errno.EACCES, 'Execution denied')
    monkeypatch.setattr(installer.subprocess, 'run', denied)
    with pytest.raises(RuntimeError, match='destination_not_executable'):
        installer.validate_destination(tmp_path / 'source', tmp_path / 'target')
    assert not (tmp_path / 'target/releases').exists()


def test_installer_exposes_startup_error_details(tmp_path):
    app = QApplication.instance() or QApplication([])
    def fail(source, base): raise updates.PackageHealthError('libExample.so: cannot open shared object file')
    window = installer.InstallerWindow(tmp_path, install=fail)
    window.show()
    QTest.mouseClick(window.action, Qt.LeftButton)
    for _ in range(100):
        app.processEvents()
        if not window.busy: break
        QTest.qWait(10)
    assert window.error_code == 'package_health_failed'
    assert window.error_button.isVisible()
    QTest.mouseClick(window.error_button, Qt.LeftButton)
    assert 'libExample.so' in window.error_view.toPlainText()
    window.close()


def test_open_failure_keeps_installer_visible_with_diagnostics(tmp_path, monkeypatch):
    app = QApplication.instance() or QApplication([])
    def fail(*args, **kwargs): raise installer.LaunchError('Graphics startup failed: test diagnostic')
    monkeypatch.setattr(installer, 'launch_installed', fail)
    window = installer.InstallerWindow(tmp_path)
    window.launcher = tmp_path / 'launch.sh'
    window.refresh()
    window.show()
    QTest.mouseClick(window.action, Qt.LeftButton)
    for _ in range(100):
        app.processEvents()
        if not window.busy: break
        QTest.qWait(10)
    assert window.isVisible()
    assert window.error_code == 'launch_error'
    assert 'Graphics startup failed' in window.error_view.toPlainText()
    window.close()


def test_real_application_reports_its_first_frame(tmp_path):
    import sys,time
    ready = tmp_path / 'ready'
    log = tmp_path / 'app.log'
    environment = dict(os.environ, QT_QPA_PLATFORM='offscreen', XDG_CONFIG_HOME=str(tmp_path / 'config'),
                       XDG_DATA_HOME=str(tmp_path / 'data'), XDG_CACHE_HOME=str(tmp_path / 'cache'))
    with log.open('w') as output:
        process = subprocess.Popen([sys.executable, '-m', 'saveorbit', '--windowed', '--no-network', '--ready-file', str(ready)],
                                   env=environment, stdout=output, stderr=output)
        try:
            deadline = time.monotonic() + 15
            while not ready.exists() and process.poll() is None and time.monotonic() < deadline:
                time.sleep(0.05)
            assert ready.exists(), log.read_text()
            assert process.poll() is None
        finally:
            process.kill()
            process.wait(timeout=5)


def test_startup_wait_captures_process_errors_and_uses_stable_cwd(tmp_path):
    launcher = tmp_path / 'launch.sh'
    launcher.write_text('#!/bin/sh\necho "missing library: startup diagnostic" >&2\nexit 2\n')
    launcher.chmod(0o755)
    with pytest.raises(installer.LaunchError) as failed:
        installer.launch_installed(launcher, wait=True)
    assert 'missing library: startup diagnostic' in failed.value.details
