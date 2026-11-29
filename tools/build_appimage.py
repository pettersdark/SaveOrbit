"""Build the graphical installer using pinned official AppImage tools/runtime."""
from pathlib import Path
import hashlib
import os
import shutil
import subprocess

from saveorbit import __version__
from saveorbit.network import download

ROOT = Path(__file__).resolve().parents[1]
FILES = {
    'appimagetool.AppImage': ('https://github.com/AppImage/appimagetool/releases/download/continuous/appimagetool-x86_64.AppImage', 'e8c1169c4af66c3184d7ee110713d4be04befe671fa358e2c1591ee840553b03'),
    'runtime-x86_64': ('https://github.com/AppImage/type2-runtime/releases/download/continuous/runtime-x86_64', '617aa77314d57c8b8e4fae9c3f0b35af7b30d5529cb69e98f64f92510ed98a46'),
    'signing-pubkey.asc': ('https://raw.githubusercontent.com/AppImage/type2-runtime/main/signing-pubkey.asc', 'db8b615eb5bbf5e8418d52906b4a492960926370e2c5041ad6acaccda56ef0c6'),
}


def build_appimage(package):
    cache = ROOT / 'vendor/appimage'
    cache.mkdir(parents=True, exist_ok=True)
    for name, (url, expected) in FILES.items():
        target = cache / name
        if not target.exists(): download(url, target, 40 * 1024 * 1024)
        with target.open('rb') as stream: actual = hashlib.file_digest(stream, 'sha256').hexdigest()
        if actual != expected: raise RuntimeError(f'AppImage build tool checksum mismatch: {name}')
    signature = cache / 'runtime-x86_64.sig'
    if not signature.exists():
        download('https://github.com/AppImage/type2-runtime/releases/download/continuous/runtime-x86_64.sig', signature, 65536)
    keyring = ROOT / 'build/appimage-keyring'
    keyring.mkdir(parents=True, exist_ok=True)
    keyring.chmod(0o700)
    gpg = ['gpg', '--batch', '--no-autostart', '--homedir', str(keyring)]
    subprocess.run([*gpg, '--import', str(cache / 'signing-pubkey.asc')], check=True)
    subprocess.run([*gpg, '--verify', str(signature), str(cache / 'runtime-x86_64')], check=True)
    appdir = ROOT / 'build/SaveOrbitInstaller.AppDir'
    if appdir.exists(): shutil.rmtree(appdir)
    appdir.mkdir()
    shutil.copytree(package, appdir / 'SaveOrbit')
    shutil.copyfile(ROOT / 'saveorbit/logo.svg', appdir / 'saveorbit.svg')
    from PySide6.QtCore import Qt
    from PySide6.QtGui import QImage, QPainter
    from PySide6.QtSvg import QSvgRenderer
    icon = QImage(256, 256, QImage.Format_ARGB32_Premultiplied)
    icon.fill(Qt.transparent)
    painter = QPainter(icon)
    QSvgRenderer(str(ROOT / 'saveorbit/logo.svg')).render(painter)
    painter.end()
    if not icon.save(str(appdir / 'saveorbit.png')):
        raise RuntimeError('Cannot render installer icon')
    shutil.copyfile(ROOT / 'assets/licenses/appimage-runtime-MIT.txt', appdir / 'APPIMAGE-RUNTIME-LICENSE.txt')
    (appdir / 'saveorbit-installer.desktop').write_text(
        '[Desktop Entry]\nType=Application\nName=Install SaveOrbit\nName[es]=Instalar SaveOrbit\n'
        f'Exec=AppRun\nIcon=saveorbit\nTerminal=false\nCategories=Utility;\nX-AppImage-Version={__version__}\n')
    (appdir / 'AppRun').write_text(
        '#!/bin/sh\nset -eu\ninstaller_dir=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)\n'
        'case "${1:-}" in --health-check|--version) exec "$installer_dir/SaveOrbit/SaveOrbit" "$@" ;; esac\n'
        'exec "$installer_dir/SaveOrbit/SaveOrbit" --installer "$@"\n')
    (appdir / 'AppRun').chmod(0o755)
    # Build workspaces may use umask 077; AppImage payload must be user-readable.
    for path in appdir.rglob('*'):
        if not path.is_symlink():
            path.chmod(0o755 if path.is_dir() or path.stat().st_mode & 0o111 else 0o644)
    appdir.chmod(0o755)
    tool = cache / 'appimagetool.AppImage'
    tool.chmod(0o755)
    destination = ROOT / 'dist' / f'SaveOrbit-Installer-v{__version__}-x86_64.AppImage'
    subprocess.run([str(tool), '--appimage-extract-and-run', '--runtime-file', str(cache / 'runtime-x86_64'),
                    '--comp', 'zstd', '--mksquashfs-opt=-processors', '--mksquashfs-opt=2',
                    '--mksquashfs-opt=-Xcompression-level', '--mksquashfs-opt=3', str(appdir), str(destination)],
                   env=dict(os.environ, ARCH='x86_64'), check=True)
    destination.chmod(0o755)
    check_root = ROOT / 'build/appimage-check'
    check_root.mkdir(exist_ok=True)
    environment = dict(os.environ, QT_QPA_PLATFORM='offscreen', SDL_VIDEODRIVER='dummy',
                       XDG_CACHE_HOME=str(check_root / 'cache'), XDG_CONFIG_HOME=str(check_root / 'config'),
                       XDG_DATA_HOME=str(check_root / 'data'))
    # Exercise the actual distributed runtime and installer, even without /dev/fuse.
    subprocess.run([str(destination), '--appimage-extract-and-run', '--health-check'], env=environment, check=True, timeout=90)
    subprocess.run([str(destination), '--appimage-extract-and-run', '--screenshot', str(check_root / 'installer.png')],
                   env=environment, check=True, timeout=90)
    return destination
