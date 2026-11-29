from __future__ import annotations

import argparse
import fcntl
import os
from pathlib import Path
import shutil
import subprocess
import sys

from . import __version__


def main():
    parser = argparse.ArgumentParser(description="SaveOrbit · Play anywhere. Continue everywhere.")
    parser.add_argument("--version", action="version", version=__version__)
    parser.add_argument("--ready-file", type=Path, help=argparse.SUPPRESS)
    parser.add_argument("--windowed", action="store_true")
    parser.add_argument("--no-network", action="store_true", help="Disable startup update requests")
    parser.add_argument("--health-check", action="store_true", help=argparse.SUPPRESS)
    parser.add_argument("--screenshot", type=Path, help=argparse.SUPPRESS)
    parser.add_argument("--installer", action="store_true", help="Open the graphical installer / Abrir el instalador gráfico")
    parser.add_argument("--install", action="store_true", help="Install for the current user / Instalar para el usuario actual")
    parser.add_argument("--no-launch", action="store_true", help=argparse.SUPPRESS)
    args = parser.parse_args()
    if args.installer or args.install:
        if not getattr(sys, "frozen", False):
            parser.error("Use the GitHub release package / Usa el paquete de GitHub")
        from .installer import install_for_user, launch_installed, run_installer
        source = Path(sys.executable).parent
        if args.installer:
            return run_installer(source, args.screenshot)
        launcher = install_for_user(source)
        print(f"Installed / Instalado: {launcher}")
        if not args.no_launch:
            launch_installed(launcher)
        return 0

    os.environ.setdefault("QT_QUICK_BACKEND", "software")
    from PySide6.QtCore import QTimer, QUrl, Qt
    from PySide6.QtGui import QGuiApplication, QIcon
    from PySide6.QtQml import QQmlApplicationEngine
    from PySide6.QtQuickControls2 import QQuickStyle
    from .bridge import Bridge
    from .input import DirectionalFocus, Gamepad
    from .state import installation_dir

    # Serialize clients; no hidden daemon and no simultaneous updater/scan instances.
    instance_lock = None
    if not args.health_check and not args.screenshot:
        base = installation_dir()
        base.mkdir(parents=True, exist_ok=True)
        instance_lock = (base / ".instance.lock").open("a")
        try:
            fcntl.flock(instance_lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            print("SaveOrbit is already running / SaveOrbit ya está abierto", file=sys.stderr)
            return 73

    QQuickStyle.setStyle("Basic")
    app = QGuiApplication([sys.argv[0]])
    app.setApplicationName("SaveOrbit")
    app.setApplicationVersion(__version__)
    app.setOrganizationName("SaveOrbit")
    app.setWindowIcon(QIcon(str(Path(__file__).parent / "logo.svg")))
    bridge = Bridge(network=not args.no_network)
    engine = QQmlApplicationEngine()
    engine.rootContext().setContextProperty("bridge", bridge)
    errors = []
    engine.warnings.connect(lambda warnings: errors.extend(str(w) for w in warnings))
    engine.load(QUrl.fromLocalFile(str(Path(__file__).parent / "qml/Main.qml")))
    if not engine.rootObjects():
        return 2
    window = engine.rootObjects()[0]
    if args.ready_file:
        acknowledged = [False]
        def first_frame():
            if acknowledged[0]: return
            pending = args.ready_file.with_suffix('.pending')
            pending.write_text(__version__)
            pending.replace(args.ready_file)
            acknowledged[0] = True
        window.frameSwapped.connect(first_frame, Qt.QueuedConnection)
        window.update()
    navigation = DirectionalFocus(app)
    window.installEventFilter(navigation)
    gamepad = None
    if not args.health_check:
        gamepad = Gamepad(window)
    if not args.windowed and not args.health_check and not args.screenshot:
        window.showFullScreen()
    if args.health_check or args.screenshot:
        if args.health_check:
            from .ludusavi import binary_path
            result = subprocess.run([binary_path(), "--version"], capture_output=True, timeout=10)
            if result.returncode: return 3
        def complete():
            if args.screenshot:
                args.screenshot.parent.mkdir(parents=True, exist_ok=True)
                if not window.grabWindow().save(str(args.screenshot)):
                    app.exit(4)
                    return
            app.exit(2 if errors else 0)
        QTimer.singleShot(800, complete)
    else:
        QTimer.singleShot(100, bridge.startup)
    result = app.exec()
    # Destroy QML objects before the context object to avoid teardown binding errors.
    del engine
    return result


if __name__ == "__main__":
    raise SystemExit(main())
