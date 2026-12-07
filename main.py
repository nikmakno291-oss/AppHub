import sys
import sqlite3
import webbrowser
from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QLineEdit, QFrame, QScrollArea, QGridLayout,
    QDialog, QSizePolicy
)

APP_DIR = Path.home() / "AppData" / "Local" / "AppHub"
APP_DIR.mkdir(parents=True, exist_ok=True)
DB_PATH = APP_DIR / "apphub.db"

APPS = [
    {"id": "steam", "name": "Steam", "category": "Игры", "icon": "🎮", "description": "Магазин и библиотека компьютерных игр.", "url": "https://store.steampowered.com/about/", "tags": "игры магазин лаунчер"},
    {"id": "epic", "name": "Epic Games Launcher", "category": "Игры", "icon": "🕹️", "description": "Игровой магазин, библиотека и лаунчер Epic Games.", "url": "https://store.epicgames.com/download", "tags": "игры магазин лаунчер"},
    {"id": "chrome", "name": "Google Chrome", "category": "Браузеры", "icon": "🌐", "description": "Популярный браузер для повседневной работы.", "url": "https://www.google.com/chrome/", "tags": "браузер интернет"},
    {"id": "firefox", "name": "Mozilla Firefox", "category": "Браузеры", "icon": "🦊", "description": "Браузер с открытым исходным кодом.", "url": "https://www.mozilla.org/firefox/", "tags": "браузер интернет"},
    {"id": "brave", "name": "Brave", "category": "Браузеры", "icon": "🦁", "description": "Браузер с акцентом на приватность.", "url": "https://brave.com/download/", "tags": "браузер приватность"},
    {"id": "obs", "name": "OBS Studio", "category": "Видео и музыка", "icon": "📹", "description": "Запись экрана и создание трансляций.", "url": "https://obsproject.com/", "tags": "стрим запись видео"},
    {"id": "vlc", "name": "VLC Media Player", "category": "Видео и музыка", "icon": "🎬", "description": "Универсальный аудио- и видеоплеер.", "url": "https://www.videolan.org/vlc/", "tags": "видео музыка плеер"},
    {"id": "audacity", "name": "Audacity", "category": "Видео и музыка", "icon": "🎧", "description": "Запись и редактирование звука.", "url": "https://www.audacityteam.org/download/", "tags": "звук аудио"},
    {"id": "blender", "name": "Blender", "category": "Графика", "icon": "🧊", "description": "3D-моделирование, анимация и визуальные эффекты.", "url": "https://www.blender.org/download/", "tags": "3d графика моделирование"},
    {"id": "gimp", "name": "GIMP", "category": "Графика", "icon": "🎨", "description": "Редактор изображений с открытым исходным кодом.", "url": "https://www.gimp.org/downloads/", "tags": "фото графика"},
    {"id": "krita", "name": "Krita", "category": "Графика", "icon": "🖌️", "description": "Программа для цифрового рисования.", "url": "https://krita.org/en/download/", "tags": "рисование графика"},
    {"id": "vscode", "name": "Visual Studio Code", "category": "Разработка", "icon": "💻", "description": "Редактор кода с поддержкой расширений.", "url": "https://code.visualstudio.com/", "tags": "код разработка"},
    {"id": "python", "name": "Python", "category": "Разработка", "icon": "🐍", "description": "Язык программирования и среда разработки.", "url": "https://www.python.org/downloads/", "tags": "код язык"},
    {"id": "git", "name": "Git", "category": "Разработка", "icon": "🔧", "description": "Система контроля версий.", "url": "https://git-scm.com/downloads", "tags": "код разработка"},
    {"id": "7zip", "name": "7-Zip", "category": "Утилиты", "icon": "📦", "description": "Бесплатный архиватор файлов.", "url": "https://www.7-zip.org/", "tags": "архиватор zip"},
    {"id": "sharex", "name": "ShareX", "category": "Утилиты", "icon": "📸", "description": "Скриншоты и запись экрана.", "url": "https://getsharex.com/", "tags": "скриншот экран"},
    {"id": "telegram", "name": "Telegram Desktop", "category": "Общение", "icon": "✈️", "description": "Приложение Telegram для Windows.", "url": "https://desktop.telegram.org/", "tags": "чат мессенджер"},
    {"id": "libreoffice", "name": "LibreOffice", "category": "Офис", "icon": "📝", "description": "Офисный пакет для документов и таблиц.", "url": "https://www.libreoffice.org/download/download-libreoffice/", "tags": "офис документы"},
    {"id": "malwarebytes", "name": "Malwarebytes", "category": "Безопасность", "icon": "🛡️", "description": "Инструмент проверки системы.", "url": "https://www.malwarebytes.com/mwb-download", "tags": "защита безопасность"},
]

CATEGORIES = ["Главная", "Все приложения", "Игры", "Браузеры", "Графика", "Видео и музыка", "Разработка", "Утилиты", "Общение", "Офис", "Безопасность", "Избранное"]

STYLE = """
QWidget { background: #171a21; color: #dfe3e6; font-family: Segoe UI; font-size: 10pt; }
QFrame#Sidebar { background: #11151c; border-right: 1px solid #292f3a; }
QLabel#Logo { color: #66c0f4; font-size: 25pt; font-weight: 800; }
QLabel#Muted { color: #8f98a0; }
QLabel#PageTitle { color: #ffffff; font-size: 22pt; font-weight: 700; }
QLineEdit { background: #252b35; border: 1px solid #353e4b; border-radius: 4px; padding: 11px 13px; color: white; }
QLineEdit:focus { border: 1px solid #66c0f4; }
QPushButton { border: 0; border-radius: 3px; padding: 9px 12px; color: #c7d5e0; }
QPushButton#Nav { text-align: left; background: transparent; padding: 10px 12px; }
QPushButton#Nav:hover, QPushButton#Nav:checked { background: #26394b; color: #ffffff; }
QPushButton#Tab { background: transparent; color: #aebbc5; border-bottom: 2px solid transparent; border-radius: 0; padding: 12px 16px; }
QPushButton#Tab:checked { color: #ffffff; border-bottom: 2px solid #66c0f4; }
QPushButton#Blue { background: #2b83c6; color: white; font-weight: 600; }
QPushButton#Blue:hover { background: #43a1e0; }
QPushButton#Soft { background: #303b49; color: #dce7ef; }
QFrame#Hero { background: #20364b; border: 1px solid #34536c; }
QFrame#Card { background: #202630; border: 1px solid #2b3440; }
QFrame#Card:hover { background: #293442; border: 1px solid #4c83a7; }
QLabel#AppIcon { background: #303d4b; font-size: 25pt; }
QLabel#AppName { color: #ffffff; font-size: 11pt; font-weight: 700; }
QScrollArea { border: none; background: transparent; }
"""

class Database:
    def __init__(self):
        self.db = sqlite3.connect(DB_PATH)
        self.db.execute("CREATE TABLE IF NOT EXISTS favorites (app_id TEXT PRIMARY KEY)")
        self.db.execute("CREATE TABLE IF NOT EXISTS history (app_id TEXT, opened_at TEXT DEFAULT CURRENT_TIMESTAMP)")
        self.db.commit()

    def favorites(self):
        return {row[0] for row in self.db.execute("SELECT app_id FROM favorites")}

    def toggle_favorite(self, app_id):
        if app_id in self.favorites():
            self.db.execute("DELETE FROM favorites WHERE app_id=?", (app_id,))
            result = False
        else:
            self.db.execute("INSERT OR IGNORE INTO favorites(app_id) VALUES (?)", (app_id,))
            result = True
        self.db.commit()
        return result

    def add_history(self, app_id):
        self.db.execute("INSERT INTO history(app_id) VALUES (?)", (app_id,))
        self.db.commit()

class DetailsDialog(QDialog):
    def __init__(self, app_data, parent=None):
        super().__init__(parent)
        self.setWindowTitle(app_data["name"])
        self.setMinimumWidth(430)
        layout = QVBoxLayout(self)
        icon = QLabel(app_data["icon"])
        icon.setAlignment(Qt.AlignCenter)
        icon.setStyleSheet("font-size: 48pt; padding: 12px;")
        layout.addWidget(icon)
        title = QLabel(app_data["name"])
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("font-size: 19pt; font-weight: 700;")
        layout.addWidget(title)
        category = QLabel(app_data["category"])
        category.setObjectName("Muted")
        category.setAlignment(Qt.AlignCenter)
        layout.addWidget(category)
        description = QLabel(app_data["description"])
        description.setWordWrap(True)
        description.setAlignment(Qt.AlignCenter)
        description.setStyleSheet("padding: 14px;")
        layout.addWidget(description)
        info = QLabel("AppHub откроет официальный сайт разработчика. Автоматическая установка пока не включена.")
        info.setObjectName("Muted")
        info.setWordWrap(True)
        layout.addWidget(info)
        button = QPushButton("Открыть страницу загрузки")
        button.setObjectName("Blue")
        button.clicked.connect(lambda: (webbrowser.open(app_data["url"]), self.accept()))
        layout.addWidget(button)

class AppCard(QFrame):
    def __init__(self, data, db, refresh, show_details):
        super().__init__()
        self.data, self.db, self.refresh = data, db, refresh
        self.setObjectName("Card")
        self.setMinimumHeight(218)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(14, 13, 14, 13)
        head = QHBoxLayout()
        icon = QLabel(data["icon"])
        icon.setObjectName("AppIcon")
        icon.setAlignment(Qt.AlignCenter)
        icon.setFixedSize(58, 58)
        head.addWidget(icon)
        head.addStretch()
        self.favorite = QPushButton("★" if data["id"] in db.favorites() else "☆")
        self.favorite.setStyleSheet("font-size: 17pt; color: #8fcfff;")
        self.favorite.clicked.connect(self.toggle_favorite)
        head.addWidget(self.favorite)
        layout.addLayout(head)
        name = QLabel(data["name"])
        name.setObjectName("AppName")
        layout.addWidget(name)
        category = QLabel(data["category"])
        category.setObjectName("Muted")
        layout.addWidget(category)
        desc = QLabel(data["description"])
        desc.setObjectName("Muted")
        desc.setWordWrap(True)
        desc.setMinimumHeight(38)
        layout.addWidget(desc)
        buttons = QHBoxLayout()
        details = QPushButton("Подробнее")
        details.setObjectName("Soft")
        details.clicked.connect(lambda: show_details(data))
        buttons.addWidget(details)
        buttons.addStretch()
        get = QPushButton("Открыть ↗")
        get.setObjectName("Blue")
        get.clicked.connect(self.open_page)
        buttons.addWidget(get)
        layout.addLayout(buttons)

    def toggle_favorite(self):
        self.db.toggle_favorite(self.data["id"])
        self.refresh()

    def open_page(self):
        self.db.add_history(self.data["id"])
        webbrowser.open(self.data["url"])

class AppHub(QMainWindow):
    def __init__(self):
        super().__init__()
        self.db = Database()
        self.current = "Главная"
        self.query = ""
        self.setWindowTitle("AppHub")
        self.resize(1320, 850)
        self.setMinimumSize(1000, 680)

        root = QWidget()
        self.setCentralWidget(root)
        shell = QHBoxLayout(root)
        shell.setContentsMargins(0, 0, 0, 0)
        shell.setSpacing(0)

        sidebar = QFrame()
        sidebar.setObjectName("Sidebar")
        sidebar.setFixedWidth(225)
        side = QVBoxLayout(sidebar)
        side.setContentsMargins(15, 22, 15, 18)
        logo = QLabel("AppHub")
        logo.setObjectName("Logo")
        side.addWidget(logo)
        caption = QLabel("ИГРОВОЙ И ПРОГРАММНЫЙ ЦЕНТР")
        caption.setObjectName("Muted")
        caption.setStyleSheet("font-size: 7pt;")
        side.addWidget(caption)
        side.addSpacing(25)
        label = QLabel("ОБЗОР")
        label.setObjectName("Muted")
        side.addWidget(label)
        self.nav = {}
        for name in CATEGORIES:
            button = QPushButton(("⌂  " if name == "Главная" else "▦  ") + name)
            button.setObjectName("Nav")
            button.setCheckable(True)
            button.setChecked(name == self.current)
            button.clicked.connect(lambda checked=False, value=name: self.select(value))
            side.addWidget(button)
            self.nav[name] = button
        side.addStretch()
        footer = QLabel("APPHUB  •  PREVIEW 0.4.0")
        footer.setObjectName("Muted")
        side.addWidget(footer)
        shell.addWidget(sidebar)

        content = QWidget()
        main = QVBoxLayout(content)
        main.setContentsMargins(28, 18, 28, 24)
        main.setSpacing(14)

        top = QHBoxLayout()
        self.tabs = {}
        for name in ("Магазин", "Библиотека"):
            tab = QPushButton(name)
            tab.setObjectName("Tab")
            tab.setCheckable(True)
            tab.setChecked(name == "Магазин")
            tab.clicked.connect(lambda checked=False, value=name: self.select("Главная" if value == "Магазин" else "Все приложения"))
            top.addWidget(tab)
            self.tabs[name] = tab
        top.addStretch()
        self.search = QLineEdit()
        self.search.setPlaceholderText("Поиск в AppHub")
        self.search.setFixedWidth(300)
        self.search.textChanged.connect(self.search_changed)
        top.addWidget(self.search)
        main.addLayout(top)

        self.page_title = QLabel("Добро пожаловать в AppHub")
        self.page_title.setObjectName("PageTitle")
        main.addWidget(self.page_title)
        self.subtitle = QLabel("Открывай для себя приложения, игры и инструменты.")
        self.subtitle.setObjectName("Muted")
        main.addWidget(self.subtitle)

        self.hero = QFrame()
        self.hero.setObjectName("Hero")
        hero_layout = QHBoxLayout(self.hero)
        hero_layout.setContentsMargins(24, 22, 24, 22)
        hero_text = QVBoxLayout()
        eyebrow = QLabel("РЕКОМЕНДУЕМ")
        eyebrow.setStyleSheet("color: #8bcfff; font-weight: 700;")
        hero_text.addWidget(eyebrow)
        hero_title = QLabel("Твой следующий\nлюбимый инструмент")
        hero_title.setStyleSheet("font-size: 23pt; font-weight: 800; color: white;")
        hero_text.addWidget(hero_title)
        hero_desc = QLabel("Собрали популярные программы для игр, творчества и работы.")
        hero_desc.setObjectName("Muted")
        hero_desc.setWordWrap(True)
        hero_text.addWidget(hero_desc)
        hero_text.addSpacing(8)
        browse = QPushButton("Смотреть каталог")
        browse.setObjectName("Blue")
        browse.clicked.connect(lambda: self.select("Все приложения"))
        browse.setMaximumWidth(180)
        hero_text.addWidget(browse)
        hero_layout.addLayout(hero_text, 3)
        art = QLabel("🎮  💻  🎨")
        art.setAlignment(Qt.AlignCenter)
        art.setStyleSheet("font-size: 35pt; background: #29445d; border-radius: 8px; padding: 20px;")
        hero_layout.addWidget(art, 2)
        main.addWidget(self.hero)

        section = QHBoxLayout()
        self.section_title = QLabel("Популярное")
        self.section_title.setStyleSheet("font-size: 16pt; font-weight: 700; color: white;")
        section.addWidget(self.section_title)
        section.addStretch()
        self.result_count = QLabel()
        self.result_count.setObjectName("Muted")
        section.addWidget(self.result_count)
        main.addLayout(section)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        self.grid_host = QWidget()
        self.grid = QGridLayout(self.grid_host)
        self.grid.setContentsMargins(2, 2, 2, 2)
        self.grid.setHorizontalSpacing(14)
        self.grid.setVerticalSpacing(14)
        scroll.setWidget(self.grid_host)
        main.addWidget(scroll, 1)
        shell.addWidget(content, 1)
        self.refresh_cards()

    def select(self, name):
        self.current = name
        for key, button in self.nav.items():
            button.setChecked(key == name)
        self.tabs["Магазин"].setChecked(name == "Главная")
        self.tabs["Библиотека"].setChecked(name == "Все приложения")
        self.page_title.setText("Добро пожаловать в AppHub" if name == "Главная" else name)
        self.subtitle.setText("Открывай для себя приложения, игры и инструменты." if name == "Главная" else "Каталог приложений AppHub")
        self.refresh_cards()

    def search_changed(self, value):
        self.query = value.casefold().strip()
        self.refresh_cards()

    def refresh_cards(self):
        while self.grid.count():
            item = self.grid.takeAt(0)
            widget = item.widget()
            if widget:
                widget.deleteLater()

        favorites = self.db.favorites()
        if self.current == "Главная":
            candidates = [a for a in APPS if a["id"] in {"steam", "epic", "obs", "blender", "chrome", "telegram"}]
            self.section_title.setText("Популярное")
            self.hero.show()
        else:
            candidates = APPS
            self.section_title.setText("Приложения")
            self.hero.hide()

        shown = []
        for app in candidates:
            if self.current in ("Главная", "Все приложения"):
                pass
            elif self.current == "Избранное":
                if app["id"] not in favorites:
                    continue
            elif app["category"] != self.current:
                continue
            searchable = " ".join((app["name"], app["category"], app["description"], app["tags"])).casefold()
            if self.query and self.query not in searchable:
                continue
            shown.append(app)

        self.result_count.setText(f"{len(shown)} приложений")
        for index, app in enumerate(shown):
            card = AppCard(app, self.db, self.refresh_cards, self.show_details)
            self.grid.addWidget(card, index // 3, index % 3)
        if not shown:
            empty = QLabel("Ничего не найдено. Попробуй изменить запрос или категорию.")
            empty.setObjectName("Muted")
            self.grid.addWidget(empty, 0, 0)

    def show_details(self, app):
        DetailsDialog(app, self).exec()

    def closeEvent(self, event):
        self.db.db.close()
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
