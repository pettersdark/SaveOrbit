import hashlib
import io
import json
from pathlib import Path
import shutil
import tarfile
import pytest

from saveorbit import updates


def release(version='0.2.0'):
    return {'tag_name': f'v{version}', 'draft': False, 'prerelease': True, 'assets': [{
        'name': f'SaveOrbit-v{version}-linux-x86_64.tar.gz',
        'browser_download_url': f'https://github.com/pettersdark/SaveOrbit/releases/download/v{version}/SaveOrbit-v{version}-linux-x86_64.tar.gz',
        'digest': 'sha256:' + 'a' * 64, 'size': 100}]}


def package(root, version):
    root.mkdir()
    (root / 'release.json').write_text(json.dumps({'version': version, 'repository': updates.REPOSITORY}))
    binary = root / 'SaveOrbit'
    binary.write_text(f'#!/bin/sh\nif [ "${{1:-}}" = "--version" ]; then echo {version}; fi\nexit 0\n')
    binary.chmod(0o755)
    return root


def test_preview_selection_requires_correct_host_digest_size_and_newer_version():
    invalid = release('0.3.0')
    invalid['assets'][0]['digest'] = None
    hostile = release('0.4.0')
    hostile['assets'][0]['browser_download_url'] = 'https://example.com/untrusted'
    selected = updates.select_release([release('0.1.0'), invalid, hostile, release('0.2.0')])
    assert selected['version'] == '0.2.0'
    assert selected['prerelease']


@pytest.mark.parametrize('kind', ['traversal', 'symlink', 'duplicate'])
def test_archive_rejects_unsafe_members(tmp_path, kind):
    archive = tmp_path / 'bad.tar.gz'
    with tarfile.open(archive, 'w:gz') as stream:
        item = tarfile.TarInfo('SaveOrbit/../../outside' if kind == 'traversal' else 'SaveOrbit/file')
        if kind == 'symlink':
            item.type = tarfile.SYMTYPE
            item.linkname = '/etc/passwd'
            stream.addfile(item)
        else:
            item.size = 1
            stream.addfile(item, io.BytesIO(b'x'))
            if kind == 'duplicate': stream.addfile(item, io.BytesIO(b'x'))
    with pytest.raises(ValueError, match='unsafe_archive'):
        updates.extract_archive(archive, tmp_path / 'extract')
    assert not (tmp_path / 'outside').exists()


def test_install_health_failure_preserves_current_and_settings(tmp_path):
    base = tmp_path / 'installed'
    first = package(tmp_path / 'first', '0.1.0')
    updates.install_package(first, base)
    (base / 'settings').write_text('preserve me')
    current = (base / 'current').resolve()
    second = package(tmp_path / 'second', '0.2.0')
    def fail(_): raise RuntimeError('package_health_failed')
    with pytest.raises(RuntimeError, match='package_health_failed'):
        updates.install_package(second, base, validate=fail)
    assert (base / 'current').resolve() == current
    assert (base / 'settings').read_text() == 'preserve me'
    assert not (base / 'releases/0.2.0').exists()


def test_install_activates_version_and_rollback_preserves_both(tmp_path):
    base = tmp_path / 'installed'
    updates.install_package(package(tmp_path / 'first', '0.1.0'), base)
    updates.install_package(package(tmp_path / 'second', '0.2.0'), base)
    assert (base / 'current').resolve().name == '0.2.0'
    assert (base / 'previous').resolve().name == '0.1.0'
    updates.rollback(base)
    assert (base / 'current').resolve().name == '0.1.0'
    assert (base / 'releases/0.2.0/SaveOrbit').exists()


def test_update_download_verifies_digest_before_extracting(tmp_path, monkeypatch):
    source = package(tmp_path / 'source', '0.2.0')
    archive = tmp_path / 'good.tar.gz'
    with tarfile.open(archive, 'w:gz') as stream: stream.add(source, arcname='SaveOrbit')
    def download(url, target, limit, cancel=None):
        shutil.copyfile(archive, target)
        return archive.stat().st_size
    monkeypatch.setattr(updates, 'download', download)
    selected = {'version': '0.2.0', 'url': 'https://github.com/example', 'size': archive.stat().st_size, 'sha256': '0' * 64}
    with pytest.raises(ValueError, match='checksum_failed'):
        updates.install_update(selected, tmp_path / 'base')
    assert not (tmp_path / 'base/current').exists()
    selected['sha256'] = hashlib.sha256(archive.read_bytes()).hexdigest()
    updates.install_update(selected, tmp_path / 'base')
    assert (tmp_path / 'base/current').resolve().name == '0.2.0'


def test_stable_launcher_recovers_previous_after_startup_failure(tmp_path, monkeypatch):
    base, home = tmp_path / 'installed', tmp_path / 'home'
    monkeypatch.setenv('XDG_DATA_HOME', str(home / '.local/share'))
    first = package(tmp_path / 'first', '0.1.0')
    second = package(tmp_path / 'second', '0.2.0')
    updates.install_package(first, base)
    updates.install_package(second, base)
    (base / 'releases/0.2.0/SaveOrbit').write_text('#!/bin/sh\nexit 2\n')
    launcher = updates.create_launchers(base, home)
    import subprocess
    assert subprocess.run([str(launcher)], timeout=5).returncode == 0
    assert (base / 'current').resolve().name == '0.1.0'


def test_updates_and_rollback_follow_custom_running_installation(tmp_path, monkeypatch):
    import sys
    base, other_data = tmp_path / 'Custom games/SaveOrbit', tmp_path / 'xdg'
    monkeypatch.setenv('XDG_DATA_HOME', str(other_data))
    updates.install_package(package(tmp_path / 'first', '0.1.2'), base)
    monkeypatch.setattr(sys, 'frozen', True, raising=False)
    monkeypatch.setattr(sys, 'executable', str(base / 'releases/0.1.2/SaveOrbit'))
    source = package(tmp_path / 'new', '0.1.3')
    archive = tmp_path / 'update.tar.gz'
    with tarfile.open(archive, 'w:gz') as stream: stream.add(source, arcname='SaveOrbit')
    def download(url, target, limit, cancel=None):
        shutil.copyfile(archive, target)
        return archive.stat().st_size
    monkeypatch.setattr(updates, 'download', download)
    updates.install_update({'version': '0.1.3', 'url': 'https://github.com/example', 'size': archive.stat().st_size,
                            'sha256': hashlib.sha256(archive.read_bytes()).hexdigest()})
    assert (base / 'current').resolve().name == '0.1.3'
    assert not (other_data / 'saveorbit').exists()
    updates.rollback()
    assert (base / 'current').resolve().name == '0.1.2'
