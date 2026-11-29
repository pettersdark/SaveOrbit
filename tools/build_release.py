"""Build a self-contained onedir package: dynamic Qt libraries remain replaceable."""
from pathlib import Path
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tarfile

from saveorbit import __version__
from saveorbit.updates import REPOSITORY, ASSET, health_check

ROOT = Path(__file__).resolve().parents[1]


def main():
    if os.environ.get('GITHUB_REF_TYPE') == 'tag' and os.environ.get('GITHUB_REF_NAME') != 'v' + __version__:
        raise RuntimeError('Git tag and application version must match')
    if not (ROOT / 'vendor/ludusavi-legal.txt').is_file() or not (ROOT / 'vendor/manifest.yaml').is_file():
        raise RuntimeError('Run: python -m tools.fetch_ludusavi')
    subprocess.run([
        sys.executable, '-m', 'PyInstaller', '--noconfirm', '--clean', '--onedir', '--name', 'SaveOrbit',
        '--paths', str(ROOT), '--collect-data', 'saveorbit',
        '--add-binary', f'{ROOT / "vendor/ludusavi"}:saveorbit/vendor',
        '--add-data', f'{ROOT / "vendor/manifest.yaml"}:saveorbit/vendor',
        '--add-data', f'{ROOT / "vendor/ludusavi-legal.txt"}:saveorbit/vendor',
        str(ROOT / 'tools/entry.py'),
    ], cwd=ROOT, check=True)
    package = ROOT / 'dist/SaveOrbit'
    (package / 'release.json').write_text(json.dumps({'version': __version__, 'repository': REPOSITORY,
        'ludusavi': '0.31.0', 'platform': 'linux-x86_64'}, indent=2) + '\n')
    (package / 'install.sh').write_text('#!/bin/sh\nset -eu\npackage_dir=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)\nexec "$package_dir/SaveOrbit" --install "$@"\n')
    (package / 'install.sh').chmod(0o755)
    for name in ('README.md', 'LICENSE', 'THIRD_PARTY_NOTICES.md'):
        shutil.copyfile(ROOT / name, package / name)
    shutil.copyfile(ROOT / 'vendor/ludusavi-legal.txt', package / 'LUDUSAVI-LICENSES.txt')
    shutil.copyfile(ROOT / 'vendor/manifest-LICENSE.txt', package / 'MANIFEST-LICENSE.txt')
    # Retain the LGPL notices accompanying the installed Python wheels.
    licenses = package / 'licenses'
    licenses.mkdir()
    import importlib.metadata
    for project in ('PySide6', 'PySide6_Essentials', 'PySide6_Addons', 'shiboken6', 'pygame-ce', 'PyYAML', 'vdf'):
        distribution = importlib.metadata.distribution(project)
        destination = licenses / project
        destination.mkdir()
        for file in distribution.files or []:
            if any(term in str(file).lower() for term in ('license', 'copying', 'copyright')):
                source = Path(distribution.locate_file(file))
                if source.is_file():
                    shutil.copyfile(source, destination / (str(file).replace('/', '_')))
    health_check(package)
    archive_path = ROOT / 'dist' / ASSET.format(version=__version__)
    # Dereference PyInstaller's internal links; updater intentionally rejects archive links.
    with tarfile.open(archive_path, 'w:gz', dereference=True) as archive:
        archive.add(package, arcname='SaveOrbit')
    from tools.build_appimage import build_appimage
    installer = build_appimage(package)
    lines = []
    for artifact in (archive_path, installer):
        with artifact.open('rb') as stream:
            digest = hashlib.file_digest(stream, 'sha256').hexdigest()
        lines.append(f'{digest}  {artifact.name}\n')
    (ROOT / 'dist/SHA256SUMS').write_text(''.join(lines))
    print(archive_path)


if __name__ == '__main__':
    main()
