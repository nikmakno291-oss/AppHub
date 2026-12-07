import sys
import sqlite3
import webbrowser
from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QLineEdit, QFrame, QScrollArea, QGridLayout,
    QMessageBox, QDialog, QSizePolicy
)

APP_DIR = Path.home() / "AppData" / "Local" / "AppHub"
APP_DIR.mkdir(parents=True, exist_ok=True)
DB_PATH = APP_DIR / "apphub.db"

APPS = [
    {"id": "chrome", "name": "Google Chrome", "category": "Браузеры", "icon": "🌐", "version": "Актуальная", "description": "Быстрый браузер для работы, учёбы и повседневного использования.", "url": "https://www.google.com/chrome/", "tags": "браузер интернет"},
    {"id": "firefox", "name": "Mozilla Firefox", "category": "Браузеры", "icon": "🦊", "version": "Актуальная", "description": "Браузер с открытым исходным кодом и гибкими настройками.", "url": "https://www.mozilla.org/firefox/", "tags": "браузер интернет"},
    {"id": "brave", "name": "Brave", "category": "Браузеры", "icon": "🦁", "version": "Актуальная", "description": "Браузер с защитой от навязчивой рекламы и трекеров.", "url": "https://brave.com/download/", "tags": "браузер приватность"},
    {"id": "vlc", "name": "VLC Media Player", "category": "Видео и музыка", "icon": "🎬", "version": "3.x", "description": "Медиаплеер для воспроизведения множества аудио- и видеоформатов.", "url": "https://www.videolan.org/vlc/", "tags": "видео музыка плеер"},
    {"id": "obs", "name": "OBS Studio", "category": "Видео и музыка", "icon": "📹", "version": "Актуальная", "description": "Запись экрана, захват источников и создание трансляций.", "url": "https://obsproject.com/", "tags": "стрим запись видео"},
    {"id": "audacity", "name": "Audacity", "category": "Видео и музыка", "icon": "🎧", "version": "Актуальная", "description": "Редактор и программа для записи звука.", "url": "https://www.audacityteam.org/download/", "tags": "звук аудио музыка"},
    {"id": "7zip", "name": "7-Zip", "category": "Системные утилиты", "icon": "📦", "version": "Актуальная", "description": "Бесплатный архиватор с поддержкой 7z, ZIP и других форматов.", "url": "https://www.7-zip.org/", "tags": "архиватор zip файлы"},
    {"id": "gimp", "name": "GIMP", "category": "Дизайн и графика", "icon": "🎨", "version": "Актуальная", "description": "Редактор изображений с открытым исходным кодом.", "url": "https://www.gimp.org/downloads/", "tags": "фото графика изображения"},
    {"id": "blender", "name": "Blender", "category": "Дизайн и графика", "icon": "🧊", "version": "Актуальная", "description": "3D-моделирование, анимация и создание визуальных эффектов.", "url": "https://www.blender.org/download/", "tags": "3d моделирование анимация"},
    {"id": "krita", "name": "Krita", "category": "Дизайн и графика", "icon": "🖌️", "version": "Актуальная", "description": "Программа для цифрового рисования и иллюстраций.", "url": "https://krita.org/en/download/", "tags": "рисование графика"},
    {"id": "vscode", "name": "Visual Studio Code", "category": "Программирование", "icon": "💻", "version": "Актуальная", "description": "Редактор кода с расширениями и встроенными инструментами.", "url": "https://code.visualstudio.com/", "tags": "код разработка редактор"},
    {"id": "python", "name": "Python", "category": "Программирование", "icon": "🐍", "version": "Актуальная", "description": "Язык программирования и среда для запуска Python-проектов.", "url": "https://www.python.org/downloads/", "tags": "код язык разработка"},
    {"id": "git", "name": "Git", "category": "Программирование", "icon": "🔧", "version": "Актуальная", "description": "Система контроля версий для разработки программ.", "url": "https://git-scm.com/downloads", "tags": "код разработка версии"},
    {"id": "libreoffice", "name": "LibreOffice", "category": "Офис", "icon": "📝", "version": "Актуальная", "description": "Офисный пакет для документов, таблиц и презентаций.", "url": "https://www.libreoffice.org/download/download-libreoffice/", "tags": "офис документы таблицы"},
    {"id": "sharex", "name": "ShareX", "category": "Системные утилиты", "icon": "📸", "version": "Актуальная", "description": "Создание скриншотов и запись экрана.", "url": "https://getsharex.com/", "tags": "скриншот запись экран"},
    {"id": "telegram", "name": "Telegram Desktop", "category": "Общение", "icon": "✈️", "version": "Актуальная", "description": "Приложение Telegram для компьютера.", "url": "https://desktop.telegram.org/", "tags": "чат общение мессенджер"},
    {"id": "steam", "name": "Steam", "category": "Игры", "icon": "🎮", "version": "Актуальная", "description": "Платформа для покупки, загрузки и запуска компьютерных игр.", "url": "https://store.steampowered.com/about/", "tags": "игры игровой магазин"},
    {"id": "epic", "name": "Epic Games Launcher", "category": "Игры", "icon": "🕹️", "version": "Актуальная", "description": "Игровой лаунчер и магазин Epic Games.", "url": "https://store.epicgames.com/download", "tags": "игры игровой магазин"},
    {"id": "malwarebytes", "name": "Malwarebytes", "category": "Безопасность", "icon": "🛡️", "version": "Актуальная", "description": "Инструмент проверки компьютера на вредоносные программы.", "url": "https://www.malwarebytes.com/mwb-download", "tags": "защита безопасность антивирус"},
]

CATEGORIES = [
    "Все приложения", "Игры", "Браузеры", "Дизайн и графика",
    "Видео и музыка", "Программирование", "Системные утилиты",
    "Безопасность", "Офис", "Общение", "Избранное"
]

STYLE = """
QWidget { background: #0b1020; color: #e8edf8; font-family: Segoe UI; font-size: 10pt; }
QFrame#Sidebar { background: #0e1629; border-right: 1px solid #202c43; }
QLabel#Brand { font-size: 25pt; font-weight: 800; color: #f4f7ff; }
QLabel#PageTitle { font-size: 22pt; font-weight: 700; }
QLabel#Muted { color: #8998b3; }
QLineEdit { background: #131e33; border: 1px solid #263653; border-radius: 10px; padding: 12px; color: #fff; }
QLineEdit:focus { border: 1px solid #4388ff; }
QPushButton { border: 0; border-radius: 9px; padding: 10px 13px; color: #c5d0e5; }
QPushButton#NavButton { background: transparent; text-align: left; }
QPushButton#NavButton:hover, QPushButton#NavButton:checked { background: #1a2b49; color: #fff; }
QPushButton#Primary { background: #347cf6; color: white; font-weight: 600; }
QPushButton#Primary:hover { background: #5592ff; }
QPushButton#Secondary { background: #1a2b49; color: #dce8ff; }
QFrame#AppCard { background: #111b2e; border: 1px solid #22314b; border-radius: 15px; }
QFrame#AppCard:hover { border: 1px solid #4388ff; background: #14213a; }
QLabel#AppIcon { background: #1b2a45; border-radius: 13px; font-size: 25pt; }
QLabel#AppName { font-size: 12pt; font-weight: 700; }
QScrollArea { border: none; }
"""

class Database:
    def __init__(self):
        self.connection = sqlite3.connect(DB_PATH)
        self.connection.execute("CREATE TABLE IF NOT EXISTS favorites (app_id TEXT PRIMARY KEY)")
        self.connection.execute("CREATE TABLE IF NOT EXISTS download_history (app_id TEXT, opened_at TEXT DEFAULT CURRENT_TIMESTAMP)")
        self.connection.commit()

    def favorites(self):
        return {row[0] for row in self.connection.execute("SELECT app_id FROM favorites")}

    def toggle_favorite(self, app_id):
        exists = self.connection.execute("SELECT 1 FROM favorites WHERE app_id=?", (app_id,)).fetchone()
        if exists:
            self.connection.execute("DELETE FROM favorites WHERE app_id=?", (app_id,))
        else:
            self.connection.execute("INSERT OR IGNORE INTO favorites(app_id) VALUES (?)", (app_id,))
        self.connection.commit()
        return not bool(exists)

    def add_history(self, app_id):
        self.connection.execute("INSERT INTO download_history(app_id) VALUES (?)", (app_id,))
        self.connection.commit()

    def history_count(self, app_id):
        return self.connection.execute("SELECT COUNT(*) FROM download_history WHERE app_id=?", (app_id,)).fetchone()[0]


class AppDetails(QDialog):
    def __init__(self, app_data, parent=None):
        super().__init__(parent)
        self.setWindowTitle(app_data["name"])
        self.setMinimumWidth(420)
        layout = QVBoxLayout(self)
        icon = QLabel(app_data["icon"])
        icon.setAlignment(Qt.AlignCenter)
        icon.setStyleSheet("font-size: 42pt;")
        layout.addWidget(icon)
        name = QLabel(app_data["name"])
        name.setStyleSheet("font-size: 18pt; font-weight: 700;")
        name.setAlignment(Qt.AlignCenter)
        layout.addWidget(name)
        meta = QLabel(f'{app_data["category"]}  •  {app_data["version"]}')
        meta.setObjectName("Muted")
        meta.setAlignment(Qt.AlignCenter)
        layout.addWidget(meta)
        description = QLabel(app_data["description"])
        description.setWordWrap(True)
        description.setAlignment(Qt.AlignCenter)
        layout.addWidget(description)
        note = QLabel("Загрузка будет открыта на официальном сайте разработчика. AppHub пока не устанавливает программы автоматически.")
        note.setObjectName("Muted")
        note.setWordWrap(True)
        layout.addWidget(note)
        button = QPushButton("Перейти к загрузке ↗")
        button.setObjectName("Primary")
        button.clicked.connect(lambda: (webbrowser.open(app_data["url"]), self.accept()))
        layout.addWidget(button)


class AppCard(QFrame):
    def __init__(self, app_data, database, on_change, on_details):
        super().__init__()
        self.app_data = app_data
        self.database = database
        self.on_change = on_change
        self.on_details = on_details
        self.setObjectName("AppCard")
        self.setMinimumHeight(205)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(15, 14, 15, 14)
        top = QHBoxLayout()
        icon = QLabel(app_data["icon"])
        icon.setObjectName("AppIcon")
        icon.setAlignment(Qt.AlignCenter)
        icon.setFixedSize(56, 56)
        top.addWidget(icon)
        top.addStretch()
        self.star = QPushButton("★" if app_data["id"] in database.favorites() else "☆")
        self.star.setFixedWidth(38)
        self.star.clicked.connect(self.toggle_favorite)
        top.addWidget(self.star)
        layout.addLayout(top)
        name = QLabel(app_data["name"])
        name.setObjectName("AppName")
        layout.addWidget(name)
        category = QLabel(app_data["category"] + "  •  " + app_data["version"])
        category.setObjectName("Muted")
        layout.addWidget(category)
        description = QLabel(app_data["description"])
        description.setObjectName("Muted")
        description.setWordWrap(True)
        description.setMinimumHeight(38)
        layout.addWidget(description)
        bottom = QHBoxLayout()
        details = QPushButton("Подробнее")
        details.setObjectName("Secondary")
        details.clicked.connect(lambda: self.on_details(app_data))
        bottom.addWidget(details)
        bottom.addStretch()
        download = QPushButton("Скачать ↗")
        download.setObjectName("Primary")
        download.clicked.connect(self.open_download)
        bottom.addWidget(download)
        layout.addLayout(bottom)

    def toggle_favorite(self):
        self.database.toggle_favorite(self.app_data["id"])
        self.star.setText("★" if self.app_data["id"] in self.database.favorites() else "☆")
        self.on_change()

    def open_download(self):
        self.database.add_history(self.app_data["id"])
        webbrowser.open(self.app_data["url"])


class AppHub(QMainWindow):
    def __init__(self):
        super().__init__()
        self.database = Database()
        self.active_category = "Все приложения"
        self.query = ""
        self.setWindowTitle("AppHub")
        self.resize(1220, 800)
        self.setMinimumSize(940, 620)

        root = QWidget()
        self.setCentralWidget(root)
        shell = QHBoxLayout(root)
        shell.setContentsMargins(0, 0, 0, 0)
        shell.setSpacing(0)

        sidebar = QFrame()
        sidebar.setObjectName("Sidebar")
        sidebar.setFixedWidth(235)
        side = QVBoxLayout(sidebar)
        side.setContentsMargins(18, 25, 18, 18)
        brand = QLabel("AppHub")
        brand.setObjectName("Brand")
        side.addWidget(brand)
        tagline = QLabel("ТВОЙ МАГАЗИН ПРИЛОЖЕНИЙ")
        tagline.setObjectName("Muted")
        tagline.setStyleSheet("font-size: 7pt; letter-spacing: 1px;")
        side.addWidget(tagline)
        side.addSpacing(28)
        section = QLabel("КАТАЛОГ")
        section.setObjectName("Muted")
        side.addWidget(section)
        self.nav_buttons = {}
        for category in CATEGORIES:
            button = QPushButton(("⌂  " if category == "Все приложения" else "☆  " if category == "Избранное" else "   ") + category)
            button.setObjectName("NavButton")
            button.setCheckable(True)
            button.setChecked(category == self.active_category)
            button.clicked.connect(lambda checked=False, value=category: self.select_category(value))
            side.addWidget(button)
            self.nav_buttons[category] = button
        side.addStretch()
        footer = QLabel("PREVIEW  •  VERSION 0.3.0")
        footer.setObjectName("Muted")
        side.addWidget(footer)
        shell.addWidget(sidebar)

        content = QWidget()
        main = QVBoxLayout(content)
        main.setContentsMargins(30, 25, 30, 25)
        main.setSpacing(18)
        header = QHBoxLayout()
        title_box = QVBoxLayout()
        self.title = QLabel("Все приложения")
        self.title.setObjectName("PageTitle")
        self.subtitle = QLabel("Находи программы для работы, творчества и игр")
        self.subtitle.setObjectName("Muted")
        title_box.addWidget(self.title)
        title_box.addWidget(self.subtitle)
        header.addLayout(title_box)
        header.addStretch()
        self.search = QLineEdit()
        self.search.setPlaceholderText("⌕  Поиск приложений...")
        self.search.setFixedWidth(310)
        self.search.textChanged.connect(self.search_changed)
        header.addWidget(self.search)
        main.addLayout(header)

        banner = QFrame()
        banner.setStyleSheet("QFrame { background: #142b50; border: 1px solid #244a7e; border-radius: 14px; }")
        banner_layout = QVBoxLayout(banner)
        banner_layout.setContentsMargins(20, 15, 20, 15)
        banner_title = QLabel("Всё нужное — в одном месте")
        banner_title.setStyleSheet("font-size: 15pt; font-weight: 700;")
        banner_text = QLabel("Выбирай приложение и переходи на официальный сайт разработчика.")
        banner_text.setObjectName("Muted")
        banner_layout.addWidget(banner_title)
        banner_layout.addWidget(banner_text)
        main.addWidget(banner)

        self.count = QLabel()
        self.count.setObjectName("Muted")
        main.addWidget(self.count)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        self.grid_host = QWidget()
        self.grid = QGridLayout(self.grid_host)
        self.grid.setContentsMargins(2, 2, 2, 2)
        self.grid.setHorizontalSpacing(15)
        self.grid.setVerticalSpacing(15)
        scroll.setWidget(self.grid_host)
        main.addWidget(scroll, 1)
        shell.addWidget(content, 1)
        self.refresh_cards()

    def select_category(self, category):
        self.active_category = category
        self.title.setText(category)
        for name, button in self.nav_buttons.items():
            button.setChecked(name == category)
        self.refresh_cards()

    def search_changed(self, value):
        self.query = value.casefold().strip()
        self.refresh_cards()

    def show_details(self, app_data):
        AppDetails(app_data, self).exec()

    def refresh_cards(self):
        while self.grid.count():
            item = self.grid.takeAt(0)
            widget = item.widget()
            if widget:
                widget.deleteLater()
        favorites = self.database.favorites()
        filtered = []
        for item in APPS:
            if self.active_category == "Избранное" and item["id"] not in favorites:
                continue
            if self.active_category not in ("Все приложения", "Избранное") and item["category"] != self.active_category:
                continue
            searchable = " ".join((item["name"], item["category"], item["description"], item["tags"])).casefold()
            if self.query and self.query not in searchable:
                continue
            filtered.append(item)
        self.count.setText(f"Найдено приложений: {len(filtered)}")
        for index, item in enumerate(filtered):
            card = AppCard(item, self.database, self.refresh_cards, self.show_details)
            self.grid.addWidget(card, index // 3, index % 3)
        if not filtered:
            empty = QLabel("Здесь пока пусто. Измени запрос или выбери другую категорию.")
            empty.setObjectName("Muted")
            self.grid.addWidget(empty, 0, 0)

    def closeEvent(self, event):
        self.database.connection.close()
        event.accept()


def main():
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    app.setStyleSheet(STYLE)
    window = AppHub()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
