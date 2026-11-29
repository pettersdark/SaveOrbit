import os
os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
os.environ.setdefault('SDL_VIDEODRIVER', 'dummy')

from pathlib import Path
from PySide6.QtCore import QObject, QUrl, Qt, QMetaObject
from PySide6.QtGui import QGuiApplication
from PySide6.QtQml import QQmlApplicationEngine
from PySide6.QtQuickControls2 import QQuickStyle
from PySide6.QtTest import QTest
import pytest

from saveorbit.bridge import Bridge
from saveorbit.input import DirectionalFocus
from saveorbit.state import Store


@pytest.fixture(scope='session')
def app():
    QQuickStyle.setStyle('Basic')
    application = QGuiApplication.instance() or QGuiApplication([])
    yield application


@pytest.fixture
def ui(app, tmp_path):
    bridge = Bridge(Store(tmp_path), network=False)
    bridge.setLanguage('es')
    engine = QQmlApplicationEngine()
    warnings = []
    engine.warnings.connect(lambda messages: warnings.extend(str(m) for m in messages))
    engine.rootContext().setContextProperty('bridge', bridge)
    engine.load(QUrl.fromLocalFile(str(Path(__file__).parents[1] / 'saveorbit/qml/Main.qml')))
    assert engine.rootObjects(), warnings
    window = engine.rootObjects()[0]
    navigation = DirectionalFocus(app)
    window.installEventFilter(navigation)
    QTest.qWait(100)
    yield bridge, window, warnings
    window.removeEventFilter(navigation)
    for name in ('keyboardDialog', 'filesDialog', 'addDialog', 'quitDialog'):
        dialog = window.findChild(QObject, name)
        if dialog and dialog.property('opened'):
            QMetaObject.invokeMethod(dialog, 'close')
    QTest.qWait(30)
    window.setProperty('allowClose', True)
    window.close()
    del engine
    app.processEvents()


def texts(window):
    return [item.property('text') for item in window.findChildren(QObject) if item.property('text')]


def test_language_theme_and_directional_focus(ui):
    bridge, window, warnings = ui
    assert 'Mis juegos' in texts(window)
    bridge.setLanguage('en')
    QTest.qWait(30)
    assert 'My games' in texts(window)
    bridge.setTheme('light')
    assert not window.property('dark')
    before = window.activeFocusItem()
    QTest.keyClick(window, Qt.Key_Down)
    assert window.activeFocusItem() != before
    assert not warnings


def test_controller_keys_can_open_add_and_keyboard(ui):
    bridge, window, warnings = ui
    button = window.findChild(QObject, 'addGameButton')
    button.forceActiveFocus()
    QTest.keyClick(window, Qt.Key_Return)
    QTest.qWait(30)
    dialog = window.findChild(QObject, 'addDialog')
    assert dialog.property('opened')
    field = window.findChild(QObject, 'newName')
    field.setProperty('text', 'Test Game')
    QTest.keyClick(window, Qt.Key_Return)
    QTest.qWait(30)
    assert window.findChild(QObject, 'keyboardDialog').property('opened')
    QTest.keyClick(window, Qt.Key_Escape)
    QTest.qWait(30)
    assert not window.findChild(QObject, 'keyboardDialog').property('opened')
    assert dialog.property('opened')
    assert not warnings


def test_resize_and_settings_updates_do_not_raise_qml_errors(ui):
    bridge, window, warnings = ui
    window.setWidth(1280); window.setHeight(720)
    window.setProperty('page', 1)
    QTest.qWait(30)
    assert 'Descargar / actualizar catálogo' in texts(window)
    window.setProperty('page', 2)
    bridge.setLanguage('en')
    QTest.qWait(30)
    assert 'Check for updates' in texts(window)
    assert not warnings


def test_found_files_are_accessible_by_controller_focus(ui):
    bridge, window, warnings = ui
    from saveorbit.discovery import manual_game
    game = manual_game('Fixture game')
    bridge._save(game)
    bridge._selected_id = game['id']
    bridge._results[game['id']] = {'state': 'found', 'files': [{'path': f'/fixture/slot-{i}.sav', 'bytes': i + 1} for i in range(25)]}
    bridge.changed.emit()
    QTest.qWait(30)
    button = window.findChild(QObject, 'viewFiles')
    button.forceActiveFocus()
    QTest.keyClick(window, Qt.Key_Return)
    QTest.qWait(30)
    assert window.findChild(QObject, 'filesDialog').property('opened')
    assert window.findChild(QObject, 'fileRows').property('count') == 20
    for _ in range(45):
        QTest.keyClick(window, Qt.Key_Down)
        focus = window.activeFocusItem().objectName()
        assert focus.startswith('fileRow-') or focus in ('filesPrevious', 'filesNext', 'filesBack')
    window.setProperty('filesPage', 1)
    QTest.qWait(30)
    assert window.findChild(QObject, 'fileRows').property('count') == 5
    assert not warnings
