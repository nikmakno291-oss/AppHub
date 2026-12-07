import os
import sys

# Conservative Chromium profile for older / unstable graphics drivers.
os.environ.setdefault("QTWEBENGINE_CHROMIUM_FLAGS", "--disable-gpu --disable-gpu-compositing --disable-features=VizDisplayCompositor")
os.environ.setdefault("QTWEBENGINE_DISABLE_SANDBOX", "0")

from pathlib import Path
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import QUrl, Qt, QCoreApplication
from PySide6.QtWebChannel import QWebChannel
from PySide6.QtWebEngineWidgets import QWebEngineView
from PySide6.QtWebEngineCore import QWebEngineSettings
from apphub_backend import AppHubBackend, APP_VERSION

def main():
    # Set before QApplication so Qt selects a conservative rendering path.
    QCoreApplication.setAttribute(Qt.ApplicationAttribute.AA_UseSoftwareOpenGL, True)
    app = QApplication(sys.argv)
    app.setApplicationName("AppHub")
    app.setApplicationVersion(APP_VERSION)
    window = QWebEngineView()
    window.setWindowTitle(f"AppHub {APP_VERSION}")
    window.resize(960, 680)
    window.setMinimumSize(760, 520)
    settings = window.settings()
    settings.setAttribute(QWebEngineSettings.WebAttribute.WebGLEnabled, False)
    settings.setAttribute(QWebEngineSettings.WebAttribute.Accelerated2dCanvasEnabled, False)
    settings.setAttribute(QWebEngineSettings.WebAttribute.PluginsEnabled, False)
    settings.setAttribute(QWebEngineSettings.WebAttribute.ScrollAnimatorEnabled, False)
    settings.setAttribute(QWebEngineSettings.WebAttribute.FullScreenSupportEnabled, False)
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
