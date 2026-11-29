from pathlib import Path
import vdf

from saveorbit.discovery import discover, manual_game
from saveorbit.state import Store


def test_steam_libraries_and_external_shortcut(tmp_path):
    steam, secondary = tmp_path / 'Steam', tmp_path / 'SD Card'
    (steam / 'steamapps').mkdir(parents=True)
    (secondary / 'steamapps').mkdir(parents=True)
    (steam / 'steamapps/libraryfolders.vdf').write_text(vdf.dumps({'libraryfolders': {'0': {'path': str(steam)}, '1': {'path': str(secondary)}}}))
    (secondary / 'steamapps/appmanifest_1086940.acf').write_text(vdf.dumps({'AppState': {'appid': '1086940', 'name': "Baldur's Gate 3", 'installdir': 'Baldurs Gate 3'}}))
    (secondary / 'steamapps/compatdata/1086940/pfx/drive_c').mkdir(parents=True)
    shortcuts = steam / 'userdata/123/config/shortcuts.vdf'
    shortcuts.parent.mkdir(parents=True)
    shortcuts.write_bytes(vdf.binary_dumps({'shortcuts': {'0': {'appid': 12345, 'AppName': 'My external game', 'StartDir': '"/games/custom"', 'LaunchOptions': ''}}}))
    games, warnings = discover([steam])
    assert not warnings
    assert len(games) == 2
    native = next(g for g in games if g['source'] == 'steam')
    external = next(g for g in games if g['source'] == 'external')
    assert native['steam_id'] == '1086940'
    assert native['prefix'].endswith('/1086940/pfx')
    assert external['steam_id'] == ''
    assert external['name'] == 'My external game'


def test_corrupt_library_is_reported_not_silently_empty(tmp_path):
    (tmp_path / 'steamapps').mkdir()
    (tmp_path / 'steamapps/appmanifest_bad.acf').write_text('"AppState" {')
    games, warnings = discover([tmp_path])
    assert games == []
    assert warnings


def test_rename_preserves_manual_link_and_prefix(tmp_path):
    store = Store(tmp_path)
    game = manual_game('Game')
    game.update(title='Canonical title', binding='manual', prefix_override='/prefix')
    store.save_game(game)
    renamed = {**game, 'name': 'Renamed'}
    for key in ('title', 'binding', 'prefix_override'): renamed.pop(key)
    result = store.merge([renamed])[0]
    assert result['title'] == 'Canonical title'
    assert result['name'] == 'Renamed'
    assert result['prefix_override'] == '/prefix'
