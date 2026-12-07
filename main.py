import os
import sys
import sqlite3
import json
import urllib.request
import urllib.error
from pathlib import Path
from urllib.parse import urlparse

from PySide6.QtCore import Qt, QUrl, QThread, Signal, QTimer
from PySide6.QtGui import QDesktopServices, QKeySequence, QShortcut
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QLineEdit, QFrame, QScrollArea, QGridLayout,
    QDialog, QSizePolicy, QMessageBox, QTextBrowser
)

APP_VERSION = "1.0.0"
GITHUB_RELEASE_API = "https://api.github.com/repos/nikmakno291-oss/AppHub/releases/latest"
RELEASE_PAGE = "https://github.com/nikmakno291-oss/AppHub/releases"
LOCAL_ROOT = Path(os.environ.get("LOCALAPPDATA", str(Path.home() / "AppData" / "Local")))
APP_DIR = LOCAL_ROOT / "AppHub"
APP_DIR.mkdir(parents=True, exist_ok=True)
DB_PATH = APP_DIR / "apphub.db"

APPS = [
    {"id":"steam","name":"Steam","category":"Игры","icon":"🎮","description":"Магазин и библиотека компьютерных игр.","url":"https://store.steampowered.com/about/","tags":"игры магазин лаунчер"},
    {"id":"epic","name":"Epic Games Launcher","category":"Игры","icon":"🕹️","description":"Игровой магазин, библиотека и лаунчер Epic Games.","url":"https://store.epicgames.com/download","tags":"игры магазин лаунчер"},
    {"id":"chrome","name":"Google Chrome","category":"Браузеры","icon":"🌐","description":"Популярный браузер для повседневной работы.","url":"https://www.google.com/chrome/","tags":"браузер интернет"},
    {"id":"firefox","name":"Mozilla Firefox","category":"Браузеры","icon":"🦊","description":"Браузер с открытым исходным кодом.","url":"https://www.mozilla.org/firefox/","tags":"браузер интернет"},
    {"id":"brave","name":"Brave","category":"Браузеры","icon":"🦁","description":"Браузер с акцентом на приватность.","url":"https://brave.com/download/","tags":"браузер приватность"},
    {"id":"obs","name":"OBS Studio","category":"Видео и музыка","icon":"📹","description":"Запись экрана и создание трансляций.","url":"https://obsproject.com/","tags":"стрим запись видео"},
    {"id":"vlc","name":"VLC Media Player","category":"Видео и музыка","icon":"🎬","description":"Универсальный аудио- и видеоплеер.","url":"https://www.videolan.org/vlc/","tags":"видео музыка плеер"},
    {"id":"audacity","name":"Audacity","category":"Видео и музыка","icon":"🎧","description":"Запись и редактирование звука.","url":"https://www.audacityteam.org/download/","tags":"звук аудио"},
    {"id":"blender","name":"Blender","category":"Графика","icon":"🧊","description":"3D-моделирование, анимация и визуальные эффекты.","url":"https://www.blender.org/download/","tags":"3d графика моделирование"},
    {"id":"gimp","name":"GIMP","category":"Графика","icon":"🎨","description":"Редактор изображений с открытым исходным кодом.","url":"https://www.gimp.org/downloads/","tags":"фото графика"},
    {"id":"krita","name":"Krita","category":"Графика","icon":"🖌️","description":"Программа для цифрового рисования.","url":"https://krita.org/en/download/","tags":"рисование графика"},
    {"id":"vscode","name":"Visual Studio Code","category":"Разработка","icon":"💻","description":"Редактор кода с поддержкой расширений.","url":"https://code.visualstudio.com/","tags":"код разработка"},
    {"id":"python","name":"Python","category":"Разработка","icon":"🐍","description":"Язык программирования и среда разработки.","url":"https://www.python.org/downloads/","tags":"код язык"},
    {"id":"git","name":"Git","category":"Разработка","icon":"🔧","description":"Система контроля версий.","url":"https://git-scm.com/downloads","tags":"код разработка"},
    {"id":"7zip","name":"7-Zip","category":"Утилиты","icon":"📦","description":"Бесплатный архиватор файлов.","url":"https://www.7-zip.org/","tags":"архиватор zip"},
    {"id":"sharex","name":"ShareX","category":"Утилиты","icon":"📸","description":"Скриншоты и запись экрана.","url":"https://getsharex.com/","tags":"скриншот экран"},
    {"id":"telegram","name":"Telegram Desktop","category":"Общение","icon":"✈️","description":"Приложение Telegram для Windows.","url":"https://desktop.telegram.org/","tags":"чат мессенджер"},
    {"id":"libreoffice","name":"LibreOffice","category":"Офис","icon":"📝","description":"Офисный пакет для документов и таблиц.","url":"https://www.libreoffice.org/download/download-libreoffice/","tags":"офис документы"},
    {"id":"malwarebytes","name":"Malwarebytes","category":"Безопасность","icon":"🛡️","description":"Инструмент проверки системы.","url":"https://www.malwarebytes.com/mwb-download","tags":"защита безопасность"},
]

CATEGORIES = ["Главная", "Все приложения", "Игры", "Браузеры", "Графика", "Видео и музыка", "Разработка", "Утилиты", "Общение", "Офис", "Безопасность", "Избранное", "История"]
APP_BY_ID = {app["id"]: app for app in APPS}

STYLE = """
QWidget { background:#171a21; color:#dfe3e6; font-family:'Segoe UI'; font-size:10pt; }
QFrame#Sidebar { background:#11151c; border-right:1px solid #292f3a; }
QLabel#Logo { color:#66c0f4; font-size:25pt; font-weight:800; }
QLabel#Muted { color:#9aa6b2; }
QLabel#PageTitle { color:white; font-size:22pt; font-weight:700; }
QLineEdit { background:#252b35; border:1px solid #353e4b; border-radius:5px; padding:11px 13px; color:white; }
QLineEdit:focus { border:1px solid #66c0f4; }
QPushButton { border:0; border-radius:4px; padding:9px 12px; color:#c7d5e0; }
QPushButton#Nav { text-align:left; background:transparent; padding:10px 12px; }
QPushButton#Nav:hover,QPushButton#Nav:checked { background:#26394b; color:white; }
QPushButton#Tab { background:transparent; color:#aebbc5; border-bottom:2px solid transparent; border-radius:0; padding:12px 16px; }
QPushButton#Tab:checked { color:white; border-bottom:2px solid #66c0f4; }
QPushButton#Blue { background:#2b83c6; color:white; font-weight:600; }
QPushButton#Blue:hover { background:#43a1e0; }
QPushButton#Soft { background:#303b49; color:#dce7ef; }
QPushButton#Danger { background:#59333a; color:#ffdce0; }
QFrame#Hero { background:#20364b; border:1px solid #34536c; border-radius:7px; }
QFrame#Card { background:#202630; border:1px solid #2b3440; border-radius:6px; }
QFrame#Card:hover { background:#293442; border:1px solid #4c83a7; }
QLabel#AppIcon { background:#303d4b; border-radius:5px; font-size:25pt; }
QLabel#AppName { color:white; font-size:11pt; font-weight:700; }
QScrollArea { border:none; background:transparent; }
"""

class Database:
    def __init__(self, path=DB_PATH):
        self.connection = sqlite3.connect(str(path))
        self.connection.execute("PRAGMA foreign_keys=ON")
        tables = {row[0] for row in self.connection.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        self.legacy_install = "favorites" in tables and "app_meta" not in tables
        self.connection.execute("CREATE TABLE IF NOT EXISTS favorites (app_id TEXT PRIMARY KEY)")
        self.connection.execute("CREATE TABLE IF NOT EXISTS app_meta (key TEXT PRIMARY KEY, value TEXT NOT NULL)")
        self.connection.execute("""CREATE TABLE IF NOT EXISTS history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            app_id TEXT NOT NULL,
            opened_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        )""")
        self.connection.commit()

    def favorites(self):
        return {row[0] for row in self.connection.execute("SELECT app_id FROM favorites")}

    def toggle_favorite(self, app_id):
        if app_id in self.favorites():
            self.connection.execute("DELETE FROM favorites WHERE app_id=?", (app_id,))
            added = False
        else:
            self.connection.execute("INSERT OR IGNORE INTO favorites(app_id) VALUES (?)", (app_id,))
            added = True
        self.connection.commit()
        return added

    def add_history(self, app_id):
        self.connection.execute("INSERT INTO history(app_id) VALUES (?)", (app_id,))
        self.connection.commit()

    def recent_history(self, limit=100):
        return [row[0] for row in self.connection.execute(
            "SELECT app_id FROM history ORDER BY opened_at DESC, rowid DESC LIMIT ?", (limit,)
        ) if row[0] in APP_BY_ID]

    def clear_history(self):
        self.connection.execute("DELETE FROM history")
        self.connection.commit()

    def get_meta(self, key, default=None):
        row = self.connection.execute("SELECT value FROM app_meta WHERE key=?", (key,)).fetchone()
        return row[0] if row else default

    def set_meta(self, key, value):
        self.connection.execute("INSERT INTO app_meta(key, value) VALUES (?, ?) ON CONFLICT(key) DO UPDATE SET value=excluded.value", (key, str(value)))
        self.connection.commit()

    def close(self):
        self.connection.close()


def valid_download_url(url):
    parsed = urlparse(url)
    return parsed.scheme == "https" and bool(parsed.netloc)



CHANGELOG_100 = """AppHub 1.0.0 — первый юбилейный выпуск!

• Обновлён статус проекта: AppHub переходит от Preview 0.5.0 к версии 1.0.0.
• Добавлен раздел настроек и центр проверки обновлений.
• Добавлена проверка последнего опубликованного релиза AppHub на GitHub.
• Добавлен просмотр истории изменений и экран «Что нового?».
• Добавлена система хранения версии последнего запуска, чтобы не показывать объявление повторно.
• Сохранены каталог, поиск, избранное и история из предыдущей версии.

Важно: установка обновлений пока выполняется через страницу релиза GitHub вручную. Полностью автоматическая замена файлов будет добавлена отдельно.
"""

def version_tuple(value):
    try:
        parts = str(value).strip().lstrip("vV").split(".")
        if len(parts) != 3 or any(not part.isdigit() for part in parts):
            return None
        return tuple(int(part) for part in parts)
    except (TypeError, ValueError):
        return None


def is_version_newer(candidate, current):
    new = version_tuple(candidate)
    old = version_tuple(current)
    return bool(new and old and new > old)


class UpdateChecker(QThread):
    finished_check = Signal(dict)
    failed = Signal(str)

    def run(self):
        request = urllib.request.Request(
            GITHUB_RELEASE_API,
            headers={"User-Agent": "AppHub-Updater", "Accept": "application/vnd.github+json"}
        )
        try:
            with urllib.request.urlopen(request, timeout=12) as response:
                data = json.loads(response.read().decode("utf-8"))
            tag = str(data.get("tag_name", "")).strip()
            version = tag.lstrip("vV")
            if not version_tuple(version):
                raise ValueError("GitHub вернул некорректный номер версии.")
            self.finished_check.emit({
                "version": version,
                "body": data.get("body") or "Для этого релиза описание изменений не опубликовано.",
                "url": data.get("html_url") or RELEASE_PAGE,
                "published_at": data.get("published_at") or ""
            })
        except urllib.error.HTTPError as error:
            if error.code == 404:
                self.failed.emit("Пока нет опубликованных релизов AppHub. Проверка станет доступна после публикации первого релиза.")
            else:
                self.failed.emit(f"GitHub вернул ошибку HTTP {error.code}.")
        except (urllib.error.URLError, TimeoutError):
            self.failed.emit("Не удалось подключиться к GitHub. Проверь интернет-соединение и повтори попытку.")
        except (ValueError, json.JSONDecodeError) as error:
            self.failed.emit(f"Не удалось прочитать информацию о релизе: {error}")


class WhatsNewDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Что нового в AppHub 1.0.0")
        self.setMinimumSize(560, 430)
        layout = QVBoxLayout(self)
        title = QLabel("🎉 AppHub 1.0.0")
        title.setStyleSheet("font-size:24pt; font-weight:800; color:#8bcfff;")
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)
        subtitle = QLabel("Первый юбилейный выпуск")
        subtitle.setObjectName("Muted")
        subtitle.setAlignment(Qt.AlignCenter)
        layout.addWidget(subtitle)
        details = QTextBrowser()
        details.setPlainText(CHANGELOG_100)
        details.setOpenExternalLinks(False)
        layout.addWidget(details, 1)
        close = QPushButton("Продолжить")
        close.setObjectName("Blue")
        close.clicked.connect(self.accept)
        layout.addWidget(close)


class SettingsDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Настройки AppHub")
        self.setMinimumSize(600, 500)
        self.checker = None
        self.latest_release = None
        layout = QVBoxLayout(self)
        title = QLabel("Настройки")
        title.setObjectName("PageTitle")
        layout.addWidget(title)
        version = QLabel(f"Установленная версия: {APP_VERSION}")
        version.setObjectName("Muted")
        layout.addWidget(version)
        section = QLabel("Обновления")
        section.setStyleSheet("font-size:16pt; font-weight:700;")
        layout.addWidget(section)
        self.status = QLabel("Нажми «Проверить обновления», чтобы узнать о новых версиях.")
        self.status.setWordWrap(True)
        self.status.setObjectName("Muted")
        layout.addWidget(self.status)
        self.changes = QTextBrowser()
        self.changes.setPlainText("ИСТОРИЯ ИЗМЕНЕНИЙ — APPHUB 1.0.0\n\n" + CHANGELOG_100)
        layout.addWidget(self.changes, 1)
        actions = QHBoxLayout()
        self.check_button = QPushButton("Проверить обновления")
        self.check_button.setObjectName("Blue")
        self.check_button.clicked.connect(self.check_updates)
        actions.addWidget(self.check_button)
        self.release_button = QPushButton("Открыть релизы GitHub ↗")
        self.release_button.setObjectName("Soft")
        self.release_button.clicked.connect(lambda: QDesktopServices.openUrl(QUrl(RELEASE_PAGE)))
        actions.addWidget(self.release_button)
        layout.addLayout(actions)
        close = QPushButton("Закрыть")
        close.clicked.connect(self.accept)
        layout.addWidget(close)

    def check_updates(self):
        if self.checker and self.checker.isRunning():
            return
        self.check_button.setEnabled(False)
        self.status.setText("Проверяем наличие новой версии…")
        self.checker = UpdateChecker(self)
        self.checker.finished_check.connect(self.on_update_result)
        self.checker.failed.connect(self.on_update_error)
        self.checker.finished.connect(lambda: self.check_button.setEnabled(True))
        self.checker.start()

    def on_update_result(self, release):
        self.latest_release = release
        self.changes.setPlainText(
            f"Последний релиз: {release['version']}\nОпубликован: {release['published_at'] or 'дата не указана'}\n\n"
            + release["body"]
        )
        if is_version_newer(release["version"], APP_VERSION):
            self.status.setText(f"Доступно обновление {release['version']}! Открой страницу релиза, чтобы скачать его.")
            self.release_button.setText("Скачать обновление ↗")
            self.release_button.clicked.disconnect()
            self.release_button.clicked.connect(lambda: QDesktopServices.openUrl(QUrl(release["url"])))
        else:
            self.status.setText(f"Установлена актуальная версия AppHub {APP_VERSION}. Последний релиз: {release['version']}.")

    def on_update_error(self, message):
        self.status.setText(message)

    def closeEvent(self, event):
        if self.checker and self.checker.isRunning():
            self.checker.wait(13000)
        event.accept()


class DetailsDialog(QDialog):
    def __init__(self, app_data, parent=None):
        super().__init__(parent)
        self.setWindowTitle(app_data["name"])
        self.setMinimumWidth(440)
        layout = QVBoxLayout(self)
        icon = QLabel(app_data["icon"])
        icon.setAlignment(Qt.AlignCenter)
        icon.setStyleSheet("font-size:48pt; padding:12px;")
        layout.addWidget(icon)
        title = QLabel(app_data["name"])
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("font-size:19pt; font-weight:700;")
        layout.addWidget(title)
        category = QLabel(app_data["category"])
        category.setObjectName("Muted")
        category.setAlignment(Qt.AlignCenter)
        layout.addWidget(category)
        description = QLabel(app_data["description"])
        description.setWordWrap(True)
        description.setAlignment(Qt.AlignCenter)
        description.setStyleSheet("padding:14px;")
        layout.addWidget(description)
        domain = urlparse(app_data["url"]).netloc
        source = QLabel(f"Официальная страница: {domain}")
        source.setObjectName("Muted")
        source.setAlignment(Qt.AlignCenter)
        layout.addWidget(source)
        note = QLabel("AppHub открывает сайт разработчика. Самостоятельное скачивание и установка пока не реализованы.")
        note.setObjectName("Muted")
        note.setWordWrap(True)
        layout.addWidget(note)
        button = QPushButton("Открыть официальный сайт ↗")
        button.setObjectName("Blue")
        button.clicked.connect(lambda: (self.open_site(app_data["url"]), self.accept()))
        layout.addWidget(button)

    @staticmethod
    def open_site(url):
        if valid_download_url(url):
            QDesktopServices.openUrl(QUrl(url))


class AppCard(QFrame):
    def __init__(self, data, database, refresh, show_details, open_site):
        super().__init__()
        self.data = data
        self.database = database
        self.refresh = refresh
        self.open_site_callback = open_site
        self.setObjectName("Card")
        self.setMinimumHeight(220)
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
        self.favorite = QPushButton("★" if data["id"] in database.favorites() else "☆")
        self.favorite.setToolTip("Убрать из избранного" if data["id"] in database.favorites() else "Добавить в избранное")
        self.favorite.setStyleSheet("font-size:17pt; color:#8fcfff;")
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
        get.clicked.connect(lambda: self.open_site_callback(data))
        buttons.addWidget(get)
        layout.addLayout(buttons)

    def toggle_favorite(self):
        self.database.toggle_favorite(self.data["id"])
        self.refresh()


class AppHub(QMainWindow):
    def __init__(self):
        super().__init__()
        self.database = Database()
        self.current = "Главная"
        self.query = ""
        self.columns = 3
        self.setWindowTitle(f"AppHub — {APP_VERSION}")
        self.resize(1320, 850)
        self.setMinimumSize(900, 620)
        self.setAcceptDrops(False)

        root = QWidget()
        self.setCentralWidget(root)
        shell = QHBoxLayout(root)
        shell.setContentsMargins(0, 0, 0, 0)
        shell.setSpacing(0)

        sidebar = QFrame()
        sidebar.setObjectName("Sidebar")
        sidebar.setFixedWidth(230)
        side = QVBoxLayout(sidebar)
        side.setContentsMargins(15, 22, 15, 18)
        logo = QLabel("AppHub")
        logo.setObjectName("Logo")
        side.addWidget(logo)
        caption = QLabel("МАГАЗИН ПРИЛОЖЕНИЙ")
        caption.setObjectName("Muted")
        caption.setStyleSheet("font-size:7pt; letter-spacing:1px;")
        side.addWidget(caption)
        side.addSpacing(24)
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
        settings_button = QPushButton("⚙  Настройки")
        settings_button.setObjectName("Nav")
        settings_button.clicked.connect(self.open_settings)
        side.addWidget(settings_button)
        footer = QLabel(f"APPHUB  •  {APP_VERSION}")
        footer.setObjectName("Muted")
        side.addWidget(footer)
        shell.addWidget(sidebar)

        content = QWidget()
        main = QVBoxLayout(content)
        main.setContentsMargins(28, 18, 28, 24)
        main.setSpacing(14)
        top = QHBoxLayout()
        self.tabs = {}
        for name, target in (("Магазин", "Главная"), ("Библиотека", "Избранное")):
            tab = QPushButton(name)
            tab.setObjectName("Tab")
            tab.setCheckable(True)
            tab.setChecked(name == "Магазин")
            tab.clicked.connect(lambda checked=False, value=target: self.select(value))
            top.addWidget(tab)
            self.tabs[name] = tab
        top.addStretch()
        self.search = QLineEdit()
        self.search.setPlaceholderText("Поиск в AppHub  (Ctrl+F)")
        self.search.setClearButtonEnabled(True)
        self.search.setFixedWidth(320)
        self.search.textChanged.connect(self.search_changed)
        top.addWidget(self.search)
        main.addLayout(top)

        self.page_title = QLabel("Добро пожаловать в AppHub")
        self.page_title.setObjectName("PageTitle")
        main.addWidget(self.page_title)
        self.subtitle = QLabel("Программы и игры для твоего компьютера.")
        self.subtitle.setObjectName("Muted")
        main.addWidget(self.subtitle)

        self.hero = QFrame()
        self.hero.setObjectName("Hero")
        hero_layout = QHBoxLayout(self.hero)
        hero_layout.setContentsMargins(24, 22, 24, 22)
        hero_text = QVBoxLayout()
        eyebrow = QLabel("ВИТРИНА APPHUB")
        eyebrow.setStyleSheet("color:#8bcfff; font-weight:700;")
        hero_text.addWidget(eyebrow)
        hero_title = QLabel("Открой для себя\nновые приложения")
        hero_title.setStyleSheet("font-size:23pt; font-weight:800; color:white;")
        hero_text.addWidget(hero_title)
        hero_desc = QLabel("Каталог программ для игр, творчества, общения и работы.")
        hero_desc.setObjectName("Muted")
        hero_desc.setWordWrap(True)
        hero_text.addWidget(hero_desc)
        hero_text.addSpacing(8)
        browse = QPushButton("Перейти в каталог")
        browse.setObjectName("Blue")
        browse.setMaximumWidth(190)
        browse.clicked.connect(lambda: self.select("Все приложения"))
        hero_text.addWidget(browse)
        hero_layout.addLayout(hero_text, 3)
        art = QLabel("🎮   💻   🎨")
        art.setAlignment(Qt.AlignCenter)
        art.setStyleSheet("font-size:34pt; background:#29445d; border-radius:8px; padding:20px;")
        hero_layout.addWidget(art, 2)
        main.addWidget(self.hero)

        section = QHBoxLayout()
        self.section_title = QLabel("Популярное")
        self.section_title.setStyleSheet("font-size:16pt; font-weight:700; color:white;")
        section.addWidget(self.section_title)
        section.addStretch()
        self.result_count = QLabel()
        self.result_count.setObjectName("Muted")
        section.addWidget(self.result_count)
        main.addLayout(section)

        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.grid_host = QWidget()
        self.grid = QGridLayout(self.grid_host)
        self.grid.setContentsMargins(2, 2, 2, 2)
        self.grid.setHorizontalSpacing(14)
        self.grid.setVerticalSpacing(14)
        self.scroll.setWidget(self.grid_host)
        main.addWidget(self.scroll, 1)
        shell.addWidget(content, 1)

        QShortcut(QKeySequence("Ctrl+F"), self, activated=self.search.setFocus)
        QShortcut(QKeySequence("Escape"), self, activated=self.clear_search)
        self.refresh_cards()
        previous_version = self.database.get_meta("last_seen_version")
        self.database.set_meta("last_seen_version", APP_VERSION)
        if (previous_version and previous_version != APP_VERSION) or self.database.legacy_install:
            QTimer.singleShot(500, lambda: WhatsNewDialog(self).exec())

    def open_settings(self):
        SettingsDialog(self).exec()

    def select(self, name):
        self.current = name
        for key, button in self.nav.items():
            button.setChecked(key == name)
        self.tabs["Магазин"].setChecked(name not in ("Избранное", "История"))
        self.tabs["Библиотека"].setChecked(name == "Избранное")
        titles = {
            "Главная": ("Добро пожаловать в AppHub", "Программы и игры для твоего компьютера."),
            "Все приложения": ("Каталог приложений", "Все программы в одном месте."),
            "Избранное": ("Моя библиотека", "Приложения, которые ты сохранил."),
            "История": ("Недавно открытые", "История переходов на сайты разработчиков."),
        }
        if name in titles:
            self.page_title.setText(titles[name][0])
            self.subtitle.setText(titles[name][1])
        else:
            self.page_title.setText(name)
            self.subtitle.setText(f"Приложения в категории «{name}».")
        self.refresh_cards()

    def search_changed(self, value):
        self.query = value.casefold().strip()
        self.refresh_cards()

    def clear_search(self):
        self.search.clear()
        self.search.clearFocus()

    def open_site(self, app):
        url = app["url"]
        if not valid_download_url(url):
            QMessageBox.warning(self, "Недоступная ссылка", "AppHub заблокировал ссылку: разрешены только HTTPS-адреса.")
            return
        domain = urlparse(url).netloc
        answer = QMessageBox.question(
            self, "Переход на сайт разработчика",
            f"Сейчас откроется внешний сайт:\n{domain}\n\nПродолжить?",
            QMessageBox.Yes | QMessageBox.No, QMessageBox.Yes
        )
        if answer == QMessageBox.Yes:
            self.database.add_history(app["id"])
            QDesktopServices.openUrl(QUrl(url))
            if self.current == "История":
                self.refresh_cards()

    def show_details(self, app):
        DetailsDialog(app, self).exec()

    def refresh_cards(self):
        while self.grid.count():
            item = self.grid.takeAt(0)
            widget = item.widget()
            if widget:
                widget.deleteLater()

        favorites = self.database.favorites()
        if self.current == "Главная":
            candidates = APPS if self.query else [a for a in APPS if a["id"] in {"steam", "epic", "obs", "blender", "chrome", "telegram"}]
            self.section_title.setText("Результаты поиска" if self.query else "Рекомендуем")
            self.hero.show()
        elif self.current == "Избранное":
            candidates = [a for a in APPS if a["id"] in favorites]
            self.section_title.setText("Сохранённое")
            self.hero.hide()
        elif self.current == "История":
            recent_ids = self.database.recent_history()
            candidates = [APP_BY_ID[app_id] for app_id in recent_ids]
            self.section_title.setText("Последние переходы")
            self.hero.hide()
        else:
            candidates = APPS
            self.section_title.setText("Каталог")
            self.hero.hide()

        shown = []
        for app in candidates:
            if self.current not in ("Главная", "Все приложения", "Избранное", "История") and app["category"] != self.current:
                continue
            searchable = " ".join((app["name"], app["category"], app["description"], app["tags"])).casefold()
            if self.query and self.query not in searchable:
                continue
            shown.append(app)

        self.result_count.setText(f"{len(shown)} приложений")
        if self.current == "История":
            clear = QPushButton("Очистить историю")
            clear.setObjectName("Danger")
            clear.clicked.connect(self.clear_history)
            self.grid.addWidget(clear, 0, 0, 1, 3)
            start_row = 1
        else:
            start_row = 0

        for index, app in enumerate(shown):
            card = AppCard(app, self.database, self.refresh_cards, self.show_details, self.open_site)
            self.grid.addWidget(card, start_row + index // self.columns, index % self.columns)

        if not shown:
            message = {
                "Избранное": "Пока ничего нет. Нажми ☆ на карточке приложения, чтобы сохранить его.",
                "История": "История пока пустая. Открытые страницы разработчиков появятся здесь.",
            }.get(self.current, "Ничего не найдено. Попробуй изменить запрос или категорию.")
            empty = QLabel(message)
            empty.setObjectName("Muted")
            empty.setWordWrap(True)
            self.grid.addWidget(empty, start_row, 0, 1, 3)

    def clear_history(self):
        answer = QMessageBox.question(self, "Очистить историю", "Удалить всю историю переходов?", QMessageBox.Yes | QMessageBox.No)
        if answer == QMessageBox.Yes:
            self.database.clear_history()
            self.refresh_cards()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        width = max(600, self.width() - 270)
        new_columns = max(1, min(4, width // 300))
        if hasattr(self, "grid") and new_columns != self.columns:
            self.columns = new_columns
            self.refresh_cards()

    def closeEvent(self, event):
        self.database.close()
        event.accept()


def main():
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    app.setStyleSheet(STYLE)
    try:
        window = AppHub()
    except sqlite3.Error as error:
        QMessageBox.critical(None, "Ошибка базы данных", f"Не удалось открыть базу AppHub:\n{error}")
        return 1
    window.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
