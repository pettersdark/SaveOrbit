import hashlib
import os
from pathlib import Path
import threading
import yaml
import pytest

from saveorbit.ludusavi import Ludusavi, scan_manual, normalize


@pytest.fixture
def actual_tool(tmp_path):
    binary = Path(__file__).parents[1] / 'vendor/ludusavi'
    if not binary.exists(): pytest.skip('Run tools/fetch_ludusavi.py for the real integration test')
    directory = tmp_path / 'isolated-config'
    directory.mkdir()
    saves = tmp_path / 'saves'
    saves.mkdir()
    file = saves / 'slot1.sav'
    file.write_bytes(b'known progress\x00\xff')
    (directory / 'manifest.yaml').write_text(yaml.safe_dump({'SaveOrbit Fixture': {'files': {str(saves / '*.sav'): {}}}}))
    tool = Ludusavi(directory, str(binary))
    tool.configure([])
    return tool, file


def test_real_cli_match_and_preview_preserves_save(actual_tool):
    tool, file = actual_tool
    before = (file.read_bytes(), file.stat().st_mtime_ns)
    game = {'name': 'SaveOrbit Fixture', 'title': 'SaveOrbit Fixture'}
    assert tool.match(game)['automatic'] == 'SaveOrbit Fixture'
    result = tool.scan(game)
    assert result['state'] == 'found'
    assert result['files'] == [{'path': str(file), 'bytes': len(before[0])}]
    assert (file.read_bytes(), file.stat().st_mtime_ns) == before
    assert not (tool.directory / 'unused-backups').exists()


def test_real_cli_unknown_title_is_not_a_false_match(actual_tool):
    tool, _ = actual_tool
    result = tool.match({'name': 'Entirely unrelated 983741'})
    assert not result['automatic']


def test_fuzzy_match_requires_confirmation(actual_tool):
    tool, _ = actual_tool
    result = tool.match({'name': 'SaveOrbit Fixtur'})
    assert not result['automatic']
    assert 'SaveOrbit Fixture' in result['candidates']


def test_corrupt_response_is_an_error(actual_tool):
    tool, _ = actual_tool
    tool.binary = '/bin/echo'
    with pytest.raises(RuntimeError, match='invalid_ludusavi_response'):
        tool.match({'name': 'Fixture'})


def test_cancelled_scan_terminates_only_its_process(actual_tool):
    tool, _ = actual_tool
    event = threading.Event()
    event.set()
    with pytest.raises(RuntimeError, match='cancelled'):
        tool.match({'name': 'Fixture'}, cancel=event)


def test_manual_folder_does_not_follow_symlinks(tmp_path):
    root, elsewhere = tmp_path / 'manual', tmp_path / 'other'
    root.mkdir(); elsewhere.mkdir()
    (root / 'save').write_bytes(b'a')
    (elsewhere / 'private').write_bytes(b'b')
    (root / 'link').symlink_to(elsewhere / 'private')
    result = scan_manual(str(root))
    assert result['state'] == 'partial'
    assert [f['path'] for f in result['files']] == [str(root / 'save')]


def test_relative_config_is_resolved_before_calling_real_cli(actual_tool, monkeypatch):
    tool, _ = actual_tool
    monkeypatch.chdir(tool.directory.parent)
    relative = Ludusavi(Path('isolated-config'), tool.binary)
    relative.configure([])
    assert relative.match({'name': 'SaveOrbit Fixture'})['automatic'] == 'SaveOrbit Fixture'
