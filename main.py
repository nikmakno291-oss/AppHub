import sys
from pathlib import Path
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import QUrl
from PySide6.QtWebChannel import QWebChannel
from PySide6.QtWebEngineWidgets import QWebEngineView
from PySide6.QtWebEngineCore import QWebEngineSettings
from apphub_backend import AppHubBackend, APP_VERSION

def main():
    app = QApplication(sys.argv)
    app.setApplicationName("AppHub")
    app.setApplicationVersion(APP_VERSION)
    window = QWebEngineView()
    window.setWindowTitle(f"AppHub {APP_VERSION}")
    window.resize(1180, 760)
    window.setMinimumSize(900, 600)
    settings = window.settings()
    settings.setAttribute(QWebEngineSettings.WebAttribute.WebGLEnabled, False)
    settings.setAttribute(QWebEngineSettings.WebAttribute.Accelerated2dCanvasEnabled, False)
    settings.setAttribute(QWebEngineSettings.WebAttribute.PluginsEnabled, False)
    backend = AppHubBackend()
    channel = QWebChannel(window.page())
    channel.registerObject("backend", backend)
    window.page().setWebChannel(channel)
    web_dir = Path(__file__).resolve().parent / "web"
    window.setUrl(QUrl.fromLocalFile(str(web_dir / "index.html")))
    window.show()
    return app.exec()

if __name__ == "__main__":
    sys.exit(main())
