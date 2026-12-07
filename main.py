import sys
import webbrowser
from PySide6.QtCore import Qt, QSize
from PySide6.QtGui import QFont
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QLineEdit, QFrame, QScrollArea, QGridLayout,
    QStackedWidget, QMessageBox
)

APPS = [
    {"name": "Google Chrome", "category": "Браузеры", "icon": "🌐", "version": "131+", "size": "Официальный сайт", "description": "Быстрый браузер для работы, учёбы и повседневного использования.", "url": "https://www.google.com/chrome/"},
    {"name": "Mozilla Firefox", "category": "Браузеры", "icon": "🦊", "version": "Последняя", "size": "Официальный сайт", "description": "Браузер с открытым исходным кодом и гибкими настройками.", "url": "https://www.mozilla.org/firefox/"},
    {"name": "VLC Media Player", "category": "Видео и музыка", "icon": "🎬", "version": "3.x", "size": "Официальный сайт", "description": "Медиаплеер, который поддерживает множество форматов.", "url": "https://www.videolan.org/vlc/"},
    {"name": "OBS Studio", "category": "Видео и музыка", "icon": "📹", "version": "Последняя", "size": "Официальный сайт", "description": "Запись экрана и создание прямых трансляций.", "url": "https://obsproject.com/"},
    {"name": "7-Zip", "category": "Системные утилиты", "icon": "📦", "version": "24.x+", "size": "Официальный сайт", "description": "Архиватор для работы с ZIP, 7z и другими форматами.", "url": "https://www.7-zip.org/"},
    {"name": "GIMP", "category": "Дизайн и графика", "icon": "🎨", "version": "Последняя", "size": "Официальный сайт", "description": "Мощный редактор изображений с открытым исходным кодом.", "url": "https://www.gimp.org/downloads/"},
    {"name": "Blender", "category": "Дизайн и графика", "icon": "🧊", "version": "Последняя", "size": "Официальный сайт", "description": "3D-моделирование, анимация и создание визуальных эффектов.", "url": "https://www.blender.org/download/"},
    {"name": "Visual Studio Code", "category": "Программирование", "icon": "💻", "version": "Последняя", "size": "Официальный сайт", "description": "Редактор кода с расширениями и встроенными инструментами.", "url": "https://code.visualstudio.com/"},
]

CATEGORIES = ["Все приложения", "Браузеры", "Игры", "Дизайн и графика", "Видео и музыка",
              "Программирование", "Системные утилиты", "Безопасность", "Офис", "ИИ", "Избранное"]

STYLE = """
QWidget { background: #0b1020; color: #e8edf8; font-family: Segoe UI; font-size: 10pt; }
QFrame#Sidebar { background: #0e1629; border-right: 1px solid #202c43; }
QLabel#Brand { font-size: 23pt; font-weight: 800; color: #f4f7ff; }
QLabel#BrandAccent { color: #4b8dff; }
QLabel#PageTitle { font-size: 22pt; font-weight: 700; }
QLabel#Muted { color: #8998b3; }
QLineEdit { background: #131e33; border: 1px solid #263653; border-radius: 10px; padding: 11px 14px; color: #fff; }
QLineEdit:focus { border: 1px solid #4388ff; }
QPushButton { border: 0; border-radius: 9px; padding: 10px 13px; color: #c5d0e5; text-align: left; }
QPushButton#NavButton { background: transparent; }
QPushButton#NavButton:hover, QPushButton#NavButton:checked { background: #1a2b49; color: #fff; }
QPushButton#Primary { background: #347cf6; color: white; font-weight: 600; text-align: center; }
QPushButton#Primary:hover { background: #5592ff; }
QFrame#AppCard { background: #111b2e; border: 1px solid #22314b; border-radius: 15px; }
QFrame#AppCard:hover { border: 1px solid #4388ff; background: #14213a; }
QLabel#AppIcon { background: #1b2a45; border-radius: 13px; font-size: 25pt; }
QLabel#AppName { font-size: 12pt; font-weight: 700; }
QScrollArea { border: none; }
"""

class AppCard(QFrame):
    def __init__(self, app, on_favorite):
        super().__init__()
        self.app = app
        self.on_favorite = on_favorite
        self.setObjectName("AppCard")
        self.setMinimumHeight(190)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(15, 14, 15, 14)
        top = QHBoxLayout()
        icon = QLabel(app["icon"])
        icon.setObjectName("AppIcon")
        icon.setAlignment(Qt.AlignCenter)
        icon.setFixedSize(54, 54)
        top.addWidget(icon)
        top.addStretch()
        self.star = QPushButton("★" if app.get("favorite") else "☆")
        self.star.setFixedWidth(38)
        self.star.clicked.connect(self.toggle_favorite)
        top.addWidget(self.star)
        layout.addLayout(top)

        name = QLabel(app["name"])
        name.setObjectName("AppName")
        layout.addWidget(name)
        category = QLabel(app["category"] + "  •  " + app["version"])
        category.setObjectName("Muted")
        layout.addWidget(category)
        desc = QLabel(app["description"])
        desc.setObjectName("Muted")
        desc.setWordWrap(True)
        desc.setMinimumHeight(38)
        layout.addWidget(desc)
        bottom = QHBoxLayout()
        size = QLabel(app["size"])
        size.setObjectName("Muted")
        bottom.addWidget(size)
        bottom.addStretch()
        download = QPushButton("Скачать ↗")
        download.setObjectName("Primary")
        download.clicked.connect(lambda: webbrowser.open(app["url"]))
        bottom.addWidget(download)
        layout.addLayout(bottom)

    def toggle_favorite(self):
        self.app["favorite"] = not self.app.get("favorite", False)
        self.star.setText("★" if self.app["favorite"] else "☆")
        self.on_favorite()

class AppHub(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("AppHub")
        self.resize(1180, 760)
        self.setMinimumSize(900, 600)
        self.active_category = "Все приложения"
        self.query = ""
        self.root = QWidget()
        self.setCentralWidget(self.root)
        shell = QHBoxLayout(self.root)
        shell.setContentsMargins(0, 0, 0, 0)
        shell.setSpacing(0)

        sidebar = QFrame()
        sidebar.setObjectName("Sidebar")
        sidebar.setFixedWidth(225)
        side = QVBoxLayout(sidebar)
        side.setContentsMargins(18, 25, 18, 18)
        brand = QLabel("AppHub")
        brand.setObjectName("Brand")
        side.addWidget(brand)
        subtitle = QLabel("ТВОЙ МАГАЗИН ПРИЛОЖЕНИЙ")
        subtitle.setObjectName("Muted")
        subtitle.setStyleSheet("font-size: 7pt; letter-spacing: 1px;")
        side.addWidget(subtitle)
        side.addSpacing(28)
        section = QLabel("БИБЛИОТЕКА")
        section.setObjectName("Muted")
        section.setStyleSheet("font-size: 8pt; font-weight: 700;")
        side.addWidget(section)
        for category in CATEGORIES:
            btn = QPushButton(("⌂  " if category == "Все приложения" else "☆  " if category == "Избранное" else "   ") + category)
            btn.setObjectName("NavButton")
            btn.setCheckable(True)
            btn.setChecked(category == self.active_category)
            btn.clicked.connect(lambda checked=False, c=category: self.select_category(c))
            side.addWidget(btn)
        side.addStretch()
        footer = QLabel("AppHub Preview  •  0.1.0")
        footer.setObjectName("Muted")
        side.addWidget(footer)
        shell.addWidget(side)

        content = QWidget()
        main = QVBoxLayout(content)
        main.setContentsMargins(30, 25, 30, 25)
        main.setSpacing(18)
        header = QHBoxLayout()
        title_box = QVBoxLayout()
        self.title = QLabel("Все приложения")
        self.title.setObjectName("PageTitle")
        self.subtitle = QLabel("Находи полезные программы в одном месте")
        self.subtitle.setObjectName("Muted")
        title_box.addWidget(self.title)
        title_box.addWidget(self.subtitle)
        header.addLayout(title_box)
        header.addStretch()
        self.search = QLineEdit()
        self.search.setPlaceholderText("⌕  Поиск приложений...")
        self.search.setFixedWidth(300)
        self.search.textChanged.connect(self.search_changed)
        header.addWidget(self.search)
        main.addLayout(header)

        banner = QFrame()
        banner.setStyleSheet("QFrame { background: #142b50; border: 1px solid #244a7e; border-radius: 14px; }")
        banner_layout = QVBoxLayout(banner)
        banner_layout.setContentsMargins(20, 15, 20, 15)
        banner_title = QLabel("Добро пожаловать в AppHub")
        banner_title.setStyleSheet("font-size: 15pt; font-weight: 700;")
        banner_text = QLabel("Каталог развивается. Кнопка «Скачать» открывает официальный сайт разработчика.")
        banner_text.setObjectName("Muted")
        banner_layout.addWidget(banner_title)
        banner_layout.addWidget(banner_text)
        main.addWidget(banner)

        self.count = QLabel("")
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
        for button in self.findChildren(QPushButton, "NavButton"):
            label = button.text().strip()
            raw = label[2:] if label.startswith(("⌂", "☆")) else label.strip()
            button.setChecked(raw == category)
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
        filtered = []
        for app in APPS:
            if self.active_category == "Избранное" and not app.get("favorite"):
                continue
            if self.active_category not in ("Все приложения", "Избранное") and app["category"] != self.active_category:
                continue
            haystack = (app["name"] + " " + app["category"] + " " + app["description"]).casefold()
            if self.query and self.query not in haystack:
                continue
            filtered.append(app)
        self.count.setText(f"Найдено приложений: {len(filtered)}")
        for index, app in enumerate(filtered):
            card = AppCard(app, self.refresh_cards)
            self.grid.addWidget(card, index // 3, index % 3)
        if not filtered:
            empty = QLabel("Ничего не найдено. Попробуй изменить запрос или категорию.")
            empty.setObjectName("Muted")
            self.grid.addWidget(empty, 0, 0)

def main():
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    app.setStyleSheet(STYLE)
    window = AppHub()
    window.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
