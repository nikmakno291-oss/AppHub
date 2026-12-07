import sys
from pathlib import Path

from PySide6.QtCore import QUrl
from PySide6.QtGui import QGuiApplication
from PySide6.QtQml import QQmlApplicationEngine

from apphub_backend import AppHubBackend, APP_VERSION


def main():
    app = QGuiApplication(sys.argv)
    app.setApplicationName("AppHub")
    app.setApplicationVersion(APP_VERSION)
    engine = QQmlApplicationEngine()
    backend = AppHubBackend()
    engine.rootContext().setContextProperty("backend", backend)
    qml_file = Path(__file__).resolve().parent / "qml" / "Main.qml"
    engine.load(QUrl.fromLocalFile(str(qml_file)))
    if not engine.rootObjects():
        return 1
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
