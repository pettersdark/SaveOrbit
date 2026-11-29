from __future__ import annotations

import os
import time

from PySide6.QtCore import QObject, QEvent, Qt, QTimer, QCoreApplication
from PySide6.QtGui import QKeyEvent
from PySide6.QtQuick import QQuickWindow


class DirectionalFocus(QObject):
    """Translate directions to Qt's native Tab traversal, preserving modal focus fences."""
    def eventFilter(self, target, event):
        if event.type() != QEvent.KeyPress or event.key() not in (Qt.Key_Up, Qt.Key_Down, Qt.Key_Left, Qt.Key_Right):
            return False
        if not isinstance(target, QQuickWindow):
            return False
        item = target.activeFocusItem()
        if item is None:
            return False
        if "Text" in item.metaObject().className() and event.key() in (Qt.Key_Left, Qt.Key_Right):
            return False
        forward = event.key() in (Qt.Key_Down, Qt.Key_Right)
        modifiers = Qt.NoModifier if forward else Qt.ShiftModifier
        key = Qt.Key_Tab if forward else Qt.Key_Backtab
        QCoreApplication.sendEvent(target, QKeyEvent(QEvent.KeyPress, key, modifiers))
        QCoreApplication.sendEvent(target, QKeyEvent(QEvent.KeyRelease, key, modifiers))
        return True


class Gamepad(QObject):
    """SDL controller input outside Steam; Steam Input keyboard mappings also work."""
    def __init__(self, window):
        super().__init__(window)
        self.window = window
        self.controllers = {}
        self.last_direction = 0
        self.timer = QTimer(self)
        self.timer.setInterval(30)
        self.timer.timeout.connect(self.poll)
        self.pygame = None
        os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")
        os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
        try:
            import pygame
            pygame.display.init()
            pygame.joystick.init()
            self.pygame = pygame
            self.timer.start()
        except Exception:
            # Steam Input remains available; never prevent app startup for SDL failure.
            pass

    def send(self, key):
        if not self.window.isActive(): return
        for kind in (QEvent.KeyPress, QEvent.KeyRelease):
            QCoreApplication.postEvent(self.window, QKeyEvent(kind, key, Qt.NoModifier))

    def poll(self):
        pg = self.pygame
        try:
            for event in pg.event.get():
                if event.type == pg.JOYDEVICEADDED:
                    joystick = pg.joystick.Joystick(event.device_index)
                    self.controllers[joystick.get_instance_id()] = joystick
                elif event.type == pg.JOYDEVICEREMOVED:
                    self.controllers.pop(event.instance_id, None)
                elif event.type == pg.JOYBUTTONDOWN:
                    # Common SDL Linux controller layout. Steam Input can override mappings.
                    keys = {0: Qt.Key_Return, 1: Qt.Key_Escape, 2: Qt.Key_F5, 7: Qt.Key_Escape}
                    if event.button in keys: self.send(keys[event.button])
            now = time.monotonic()
            if now - self.last_direction < 0.19: return
            for controller in self.controllers.values():
                x, y = controller.get_hat(0) if controller.get_numhats() else (0, 0)
                if controller.get_numaxes() >= 2:
                    ax, ay = controller.get_axis(0), controller.get_axis(1)
                    if abs(ax) > 0.6: x = 1 if ax > 0 else -1
                    if abs(ay) > 0.6: y = -1 if ay > 0 else 1
                key = Qt.Key_Left if x < 0 else Qt.Key_Right if x > 0 else Qt.Key_Up if y > 0 else Qt.Key_Down if y < 0 else None
                if key:
                    self.send(key)
                    self.last_direction = now
                    break
        except Exception:
            # A controller can disappear mid-frame.
            self.controllers.clear()
