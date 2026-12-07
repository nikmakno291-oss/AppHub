import os
import sys
import json
import ctypes
import subprocess
import shutil
import urllib.request
from pathlib import Path

from PySide6.QtCore import QObject, QAbstractListModel, QModelIndex, Qt, Signal, Slot, QThread
from PySide6.QtWidgets import QMessageBox

APP_VERSION = "1.7.0"
ROOT = Path(os.environ.get("LOCALAPPDATA", str(Path.home() / "AppData/Local"))) / "AppHub"
DOWNLOADS = ROOT / "Downloads"
ROOT.mkdir(parents=True, exist_ok=True)
DOWNLOADS.mkdir(parents=True, exist_ok=True)

CATALOG = [
 {"id":"steam","name":"Steam","category":"Игры","description":"Магазин и библиотека компьютерных игр.","icon":"https://cdn.simpleicons.org/steam/FFFFFF","download":"https://cdn.akamai.steamstatic.com/client/installer/SteamSetup.exe","package":"Valve.Steam"},
 {"id":"epic","name":"Epic Games Launcher","category":"Игры","description":"Игровой магазин, библиотека и лаунчер Epic Games.","icon":"https://cdn.simpleicons.org/epicgames/FFFFFF","download":None,"package":"EpicGames.EpicGamesLauncher"},
 {"id":"chrome","name":"Google Chrome","category":"Браузеры","description":"Браузер Google Chrome.","icon":"https://cdn.simpleicons.org/googlechrome/FFFFFF","download":"https://dl.google.com/dl/chrome/install/googlechromestandaloneenterprise64.msi","package":"Google.Chrome"},
 {"id":"firefox","name":"Mozilla Firefox","category":"Браузеры","description":"Браузер с открытым исходным кодом.","icon":"https://cdn.simpleicons.org/firefox/FFFFFF","download":"https://download.mozilla.org/?product=firefox-latest-ssl&os=win64&lang=ru","package":"Mozilla.Firefox"},
 {"id":"brave","name":"Brave","category":"Браузеры","description":"Браузер с акцентом на приватность.","icon":"https://cdn.simpleicons.org/brave/FFFFFF","download":"https://laptop-updates.brave.com/latest/winx64","package":"Brave.Brave"},
 {"id":"obs","name":"OBS Studio","category":"Видео и музыка","description":"Запись экрана и создание трансляций.","icon":"https://cdn.simpleicons.org/obsstudio/FFFFFF","download":None,"package":"OBSProject.OBSStudio"},
 {"id":"vlc","name":"VLC Media Player","category":"Видео и музыка","description":"Универсальный аудио- и видеоплеер.","icon":"https://cdn.simpleicons.org/vlcmediaplayer/FFFFFF","download":None,"package":"VideoLAN.VLC"},
 {"id":"audacity","name":"Audacity","category":"Видео и музыка","description":"Запись и редактирование звука.","icon":"https://cdn.simpleicons.org/audacity/FFFFFF","download":None,"package":"Audacity.Audacity"},
 {"id":"blender","name":"Blender","category":"Графика","description":"3D-моделирование, анимация и визуальные эффекты.","icon":"https://cdn.simpleicons.org/blender/FFFFFF","download":None,"package":"BlenderFoundation.Blender"},
 {"id":"gimp","name":"GIMP","category":"Графика","description":"Редактор изображений с открытым исходным кодом.","icon":"https://cdn.simpleicons.org/gimp/FFFFFF","download":None,"package":"GIMP.GIMP"},
 {"id":"krita","name":"Krita","category":"Графика","description":"Программа для цифрового рисования.","icon":"https://cdn.simpleicons.org/krita/FFFFFF","download":None,"package":"KDE.Krita"},
 {"id":"vscode","name":"Visual Studio Code","category":"Разработка","description":"Редактор кода с поддержкой расширений.","icon":"https://cdn.simpleicons.org/visualstudiocode/FFFFFF","download":"https://update.code.visualstudio.com/latest/win32-x64-user/stable","package":"Microsoft.VisualStudioCode"},
 {"id":"python","name":"Python","category":"Разработка","description":"Язык программирования и среда разработки.","icon":"https://cdn.simpleicons.org/python/FFFFFF","download":None,"package":"Python.Python.3.13"},
 {"id":"git","name":"Git","category":"Разработка","description":"Система контроля версий.","icon":"https://cdn.simpleicons.org/git/FFFFFF","download":None,"package":"Git.Git"},
 {"id":"7zip","name":"7-Zip","category":"Утилиты","description":"Бесплатный архиватор файлов.","icon":"https://cdn.simpleicons.org/7zip/FFFFFF","download":None,"package":"7zip.7zip"},
 {"id":"sharex","name":"ShareX","category":"Утилиты","description":"Скриншоты и запись экрана.","icon":"https://cdn.simpleicons.org/sharex/FFFFFF","download":None,"package":"ShareX.ShareX"},
 {"id":"telegram","name":"Telegram Desktop","category":"Общение","description":"Приложение Telegram для Windows.","icon":"https://cdn.simpleicons.org/telegram/FFFFFF","download":"https://telegram.org/dl/desktop/win64","package":"Telegram.TelegramDesktop"},
 {"id":"libreoffice","name":"LibreOffice","category":"Офис","description":"Офисный пакет для документов и таблиц.","icon":"https://cdn.simpleicons.org/libreoffice/FFFFFF","download":None,"package":"TheDocumentFoundation.LibreOffice"},
 {"id":"malwarebytes","name":"Malwarebytes","category":"Безопасность","description":"Инструмент проверки системы.","icon":"https://cdn.simpleicons.org/malwarebytes/FFFFFF","download":None,"package":"Malwarebytes.Malwarebytes"},
 {"id":"visualstudio","name":"Visual Studio Community","category":"Программирование","description":"Полноценная IDE для .NET и C++.","icon":"https://cdn.simpleicons.org/visualstudio/FFFFFF","download":None,"package":"Microsoft.VisualStudio.2022.Community"},
 {"id":"docker","name":"Docker Desktop","category":"Программирование","description":"Контейнеры и локальная среда разработки.","icon":"https://cdn.simpleicons.org/docker/FFFFFF","download":None,"package":"Docker.DockerDesktop"},
 {"id":"nodejs","name":"Node.js LTS","category":"Программирование","description":"Среда JavaScript и npm.","icon":"https://cdn.simpleicons.org/nodedotjs/FFFFFF","download":None,"package":"OpenJS.NodeJS.LTS"},
 {"id":"openjdk","name":"Eclipse Temurin JDK","category":"Программирование","description":"Комплект разработки Java.","icon":"https://cdn.simpleicons.org/eclipseide/FFFFFF","download":None,"package":"EclipseAdoptium.Temurin.21.JDK"},
 {"id":"intellij","name":"IntelliJ IDEA Community","category":"Программирование","description":"IDE для Java и JVM.","icon":"https://cdn.simpleicons.org/intellijidea/FFFFFF","download":None,"package":"JetBrains.IntelliJIDEA.Community"},
 {"id":"pycharm","name":"PyCharm Community","category":"Программирование","description":"Среда разработки Python.","icon":"https://cdn.simpleicons.org/pycharm/FFFFFF","download":None,"package":"JetBrains.PyCharm.Community"},
 {"id":"androidstudio","name":"Android Studio","category":"Программирование","description":"IDE для Android.","icon":"https://cdn.simpleicons.org/androidstudio/FFFFFF","download":None,"package":"Google.AndroidStudio"},
 {"id":"postgresql","name":"PostgreSQL","category":"Программирование","description":"Реляционная система баз данных.","icon":"https://cdn.simpleicons.org/postgresql/FFFFFF","download":None,"package":"PostgreSQL.PostgreSQL"},
 {"id":"dbeaver","name":"DBeaver Community","category":"Программирование","description":"Клиент для баз данных.","icon":"https://cdn.simpleicons.org/dbeaver/FFFFFF","download":None,"package":"dbeaver.dbeaver"},
 {"id":"postman","name":"Postman","category":"Программирование","description":"Работа с API и HTTP-запросами.","icon":"https://cdn.simpleicons.org/postman/FFFFFF","download":None,"package":"Postman.Postman"},
 {"id":"githubdesktop","name":"GitHub Desktop","category":"Программирование","description":"Графический клиент GitHub.","icon":"https://cdn.simpleicons.org/github/FFFFFF","download":None,"package":"GitHub.GitHubDesktop"},
 {"id":"terminal","name":"Windows Terminal","category":"Программирование","description":"Современный терминал Windows.","icon":"https://cdn.simpleicons.org/windowsterminal/FFFFFF","download":None,"package":"Microsoft.WindowsTerminal"},
 {"id":"powershell","name":"PowerShell 7","category":"Программирование","description":"Командная оболочка PowerShell.","icon":"https://cdn.simpleicons.org/powershell/FFFFFF","download":None,"package":"Microsoft.PowerShell"},
 {"id":"cmake","name":"CMake","category":"Программирование","description":"Конфигурация и сборка проектов.","icon":"https://cdn.simpleicons.org/cmake/FFFFFF","download":None,"package":"Kitware.CMake"},
 {"id":"golang","name":"Go","category":"Программирование","description":"Компилятор и инструменты Go.","icon":"https://cdn.simpleicons.org/go/FFFFFF","download":None,"package":"GoLang.Go"},
 {"id":"rust","name":"Rustup","category":"Программирование","description":"Установка Rust и Cargo.","icon":"https://cdn.simpleicons.org/rust/FFFFFF","download":None,"package":"Rustlang.Rustup"},
 {"id":"dotnet","name":".NET SDK","category":"Программирование","description":"SDK для приложений .NET.","icon":"https://cdn.simpleicons.org/dotnet/FFFFFF","download":None,"package":"Microsoft.DotNet.SDK.8"},
 {"id":"sqlitebrowser","name":"DB Browser for SQLite","category":"Программирование","description":"Визуальная работа с SQLite.","icon":"https://cdn.simpleicons.org/sqlite/FFFFFF","download":None,"package":"DBBrowserForSQLite.DBBrowserForSQLite"},
 {"id":"php","name":"PHP","category":"Программирование","description":"Язык веб-разработки PHP.","icon":"https://cdn.simpleicons.org/php/FFFFFF","download":None,"package":"PHP.PHP"},
 {"id":"ruby","name":"Ruby","category":"Программирование","description":"Язык программирования Ruby.","icon":"https://cdn.simpleicons.org/ruby/FFFFFF","download":None,"package":"RubyInstallerTeam.RubyWithDevkit.3.3"}
]

class ListModel(QAbstractListModel):
    NameRole = Qt.UserRole + 1
    IdRole = Qt.UserRole + 2
    CategoryRole = Qt.UserRole + 3
    DescriptionRole = Qt.UserRole + 4
    IconRole = Qt.UserRole + 5
    VersionRole = Qt.UserRole + 6
    PublisherRole = Qt.UserRole + 7
    InstalledRole = Qt.UserRole + 8
    DownloadableRole = Qt.UserRole + 9
    StatusRole = Qt.UserRole + 10
    DownloadedRole = Qt.UserRole + 11

    def __init__(self, rows=None):
        super().__init__()
        self.rows = rows or []

    def roleNames(self):
        return {self.NameRole:b"name", self.IdRole:b"appId", self.CategoryRole:b"category",
                self.DescriptionRole:b"description", self.IconRole:b"icon",
                self.VersionRole:b"version", self.PublisherRole:b"publisher",
                self.InstalledRole:b"installed", self.DownloadableRole:b"downloadable",
                self.StatusRole:b"status", self.DownloadedRole:b"downloaded"}

    def rowCount(self, parent=QModelIndex()):
        return len(self.rows)

    def data(self, index, role=Qt.DisplayRole):
        if not index.isValid() or index.row() >= len(self.rows):
            return None
        row = self.rows[index.row()]
        mapping = {self.NameRole:"name", self.IdRole:"id", self.CategoryRole:"category",
                   self.DescriptionRole:"description", self.IconRole:"icon",
                   self.VersionRole:"version", self.PublisherRole:"publisher",
                   self.InstalledRole:"installed", self.DownloadableRole:"downloadable",
                   self.StatusRole:"status", self.DownloadedRole:"downloaded"}
        if role == Qt.DisplayRole:
            return row.get("name", "")
        key = mapping.get(role)
        return row.get(key) if key else None

    def replace(self, rows):
        self.beginResetModel()
        self.rows = rows
        self.endResetModel()

class DownloadWorker(QThread):
    progress = Signal(str, int)
    done = Signal(str, str)
    failed = Signal(str, str)

    def __init__(self, app_id, url, package, destination):
        super().__init__()
        self.app_id, self.url, self.package, self.destination = app_id, url, package, destination

    def run(self):
        try:
            if self.url:
                request = urllib.request.Request(self.url, headers={"User-Agent": "AppHub/1.1"})
                with urllib.request.urlopen(request, timeout=30) as response:
                    total = int(response.headers.get("Content-Length") or 0)
                    downloaded = 0
                    with open(self.destination, "wb") as output:
                        while True:
                            chunk = response.read(256 * 1024)
                            if not chunk:
                                break
                            output.write(chunk)
                            downloaded += len(chunk)
                            self.progress.emit(self.app_id, int(downloaded * 100 / total) if total else 0)
                selected = Path(self.destination)
            else:
                folder = Path(self.destination).parent / self.app_id
                folder.mkdir(parents=True, exist_ok=True)
                result = subprocess.run(
                    ["winget", "download", "--id", self.package, "--exact",
                     "--download-directory", str(folder), "--accept-source-agreements",
                     "--accept-package-agreements"],
                    capture_output=True, text=True, timeout=600,
                    creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0)
                )
                if result.returncode:
                    raise RuntimeError((result.stderr or result.stdout or "WinGet не смог скачать пакет.").strip()[-1200:])
                candidates = [p for p in folder.rglob("*") if p.is_file() and p.suffix.lower() in
                              (".exe", ".msi", ".msix", ".msixbundle", ".appx")]
                if not candidates:
                    raise RuntimeError("Установочный файл не найден после загрузки через WinGet.")
                selected = max(candidates, key=lambda p: p.stat().st_mtime)
            if selected.stat().st_size < 1024:
                raise ValueError("Загруженный файл слишком маленький.")
            self.done.emit(self.app_id, str(selected))
        except Exception as exc:
            try:
                Path(self.destination).unlink(missing_ok=True)
            except OSError:
                pass
            self.failed.emit(self.app_id, str(exc))

class AppHubBackend(QObject):
    changed = Signal()
    message = Signal(str)
    downloadProgress = Signal(str, int)
    downloadFinished = Signal(str, str)
    downloadFailed = Signal(str, str)

    def __init__(self):
        super().__init__()
        self.catalog = CATALOG
        self.installed = []
        self.downloads = {}
        self.downloaded_paths = {}
        self.workers = []
        self.appsModel = ListModel()
        self.installedModel = ListModel()

    def _windows_registry_apps(self):
        if sys.platform != "win32":
            return []
        import winreg
        roots = [
            (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall"),
            (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall"),
            (winreg.HKEY_CURRENT_USER, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall")
        ]
        found = []
        for root, path in roots:
            try:
                key = winreg.OpenKey(root, path)
            except OSError:
                continue
            with key:
                for i in range(winreg.QueryInfoKey(key)[0]):
                    try:
                        sub_name = winreg.EnumKey(key, i)
                        with winreg.OpenKey(key, sub_name) as sub:
                            values = {}
                            for name in ("DisplayName","DisplayVersion","Publisher","InstallLocation","DisplayIcon","UninstallString","QuietUninstallString"):
                                try:
                                    values[name] = winreg.QueryValueEx(sub, name)[0]
                                except OSError:
                                    pass
                            display = str(values.get("DisplayName", "")).strip()
                            if not display or values.get("SystemComponent") == 1:
                                continue
                            found.append({
                                "name":display, "version":str(values.get("DisplayVersion","—")),
                                "publisher":str(values.get("Publisher","Не указан")),
                                "location":str(values.get("InstallLocation","")),
                                "iconPath":str(values.get("DisplayIcon","")),
                                "uninstall":str(values.get("QuietUninstallString") or values.get("UninstallString","")),
                                "registryKey":sub_name
                            })
                    except OSError:
                        continue
        unique = {}
        for item in found:
            unique[item["name"].casefold()] = item
        return list(unique.values())

    def _match_catalog(self, installed):
        names = {"steam":["steam"],"epic":["epic games"],"chrome":["google chrome"],"firefox":["mozilla firefox","firefox"],
                 "brave":["brave"],"obs":["obs studio"],"vlc":["vlc media"],"audacity":["audacity"],"blender":["blender"],
                 "gimp":["gimp"],"krita":["krita"],"vscode":["visual studio code"],"python":["python "],
                 "git":["git"],"7zip":["7-zip","7zip"],"sharex":["sharex"],"telegram":["telegram desktop"],
                 "libreoffice":["libreoffice"],"malwarebytes":["malwarebytes"],"visualstudio":["visual studio"],"docker":["docker desktop"],"nodejs":["node.js"],"openjdk":["eclipse temurin","jdk"],"intellij":["intellij idea"],"pycharm":["pycharm"],"androidstudio":["android studio"],"postgresql":["postgresql"],"dbeaver":["dbeaver"],"postman":["postman"],"githubdesktop":["github desktop"],"terminal":["windows terminal"],"powershell":["powershell 7"],"cmake":["cmake"],"golang":["go programming language"],"rust":["rustup"],"dotnet":[".net sdk","microsoft .net"],"sqlitebrowser":["db browser for sqlite","sqlitebrowser"],"php":["php"],"ruby":["ruby"]}
        result = []
        for app in self.catalog:
            matches = [x for x in installed if any(token in x["name"].casefold() for token in names.get(app["id"], []))]
            result.append({**app, "installed":bool(matches), "version":matches[0]["version"] if matches else "",
                           "publisher":matches[0]["publisher"] if matches else "",
                           "downloadable":True, "downloaded":app["id"] in self.downloaded_paths,
                           "status":"Установлено" if matches else "Не установлено"})
        return result

    @Slot()
    def refreshInstalled(self):
        self.installed = self._windows_registry_apps()
        self.installedModel.replace([{"name":x["name"],"version":x["version"],"publisher":x["publisher"],
                                      "id":x["registryKey"],"category":"Установлено",
                                      "description":x.get("location") or "Расположение не указано",
                                      "icon":x.get("iconPath",""),"installed":True,"downloadable":False,
                                      "status":"Установлено","downloaded":False} for x in self.installed])
        self.appsModel.replace(self._match_catalog(self.installed))
        self.changed.emit()

    @Slot(result=str)
    def getCatalogJson(self):
        return json.dumps(self._match_catalog(self.installed), ensure_ascii=False)

    @Slot(result=str)
    def getInstalledJson(self):
        return json.dumps([
            {"id":x["registryKey"],"name":x["name"],"version":x["version"],
             "publisher":x["publisher"],"description":x.get("location") or "Расположение не указано",
             "category":"Установлено","installed":True,"status":"Установлено"}
            for x in self.installed
        ], ensure_ascii=False)

    @Slot(result=str)
    def getSystemInfoJson(self):
        return json.dumps({
            "version": APP_VERSION,
            "platform": sys.platform,
            "installedCount": len(self.installed),
            "catalogCount": len(self.catalog),
            "downloadFolder": str(DOWNLOADS)
        }, ensure_ascii=False)

    @Slot(str)
    def showPage(self, page):
        self.message.emit(page)

    @Slot(str)
    def downloadApp(self, app_id):
        app = next((x for x in self.catalog if x["id"] == app_id), None)
        if not app:
            self.message.emit("Приложение не найдено.")
            return
        if not app.get("download") and not app.get("package"):
            self.message.emit("Для приложения не настроен источник загрузки.")
            return
        if not app.get("download") and sys.platform != "win32":
            self.message.emit("Для загрузки этого пакета требуется Windows и winget.")
            return
        if app_id in self.downloads and self.downloads[app_id].isRunning():
            self.message.emit("Загрузка уже выполняется.")
            return
        suffix = ".msi" if ".msi" in (app.get("download") or "").lower() else ".exe"
        destination = DOWNLOADS / f"{app_id}-installer{suffix}"
        worker = DownloadWorker(app_id, app.get("download"), app.get("package"), str(destination))
        worker.progress.connect(self.downloadProgress)
        worker.done.connect(self._download_done)
        worker.failed.connect(self._download_failed)
        self.downloads[app_id] = worker
        self.workers.append(worker)
        worker.start()
        self.message.emit("Загрузка началась: " + app["name"])

    def _download_done(self, app_id, path):
        self.downloaded_paths[app_id] = path
        self.appsModel.replace(self._match_catalog(self.installed))
        self.downloadFinished.emit(app_id, path)
        self.message.emit("Загрузка завершена. Установщик сохранён: " + path)

    def _download_failed(self, app_id, error):
        self.downloadFailed.emit(app_id, error)
        self.message.emit("Ошибка загрузки: " + error)

    @Slot(str)
    def openDownloaded(self, app_id):
        path = Path(self.downloaded_paths.get(app_id, ""))
        if not path.is_file():
            self.message.emit("Сначала скачай установщик.")
            return
        try:
            os.startfile(str(path))
        except Exception as exc:
            self.message.emit("Не удалось открыть установщик: " + str(exc))

    @Slot(str)
    def openRegistryApp(self, registry_key):
        item = next((x for x in self.installed if x["registryKey"] == registry_key), None)
        if not item:
            self.message.emit("Программа не найдена в текущем списке.")
            return
        icon = item.get("iconPath", "").split(",")[0].strip().strip('"')
        candidates = [Path(icon)] if icon else []
        folder = Path(item.get("location") or "")
        if folder.is_dir():
            candidates.extend(folder.glob("*.exe"))
        for candidate in candidates:
            if candidate.is_file():
                try:
                    os.startfile(str(candidate))
                    return
                except OSError:
                    continue
        self.message.emit("Путь запуска не найден. Попробуй открыть программу через меню Пуск.")

    @Slot(str)
    def openInstalled(self, app_id):
        app = next((x for x in self.catalog if x["id"] == app_id), None)
        if not app:
            return
        matches = self._matching_installed(app_id)
        for item in matches:
            candidates = []
            icon = item.get("iconPath","").split(",")[0].strip('"')
            if icon and Path(icon).is_file():
                candidates.append(icon)
            folder = Path(item.get("location") or "")
            if folder.is_dir():
                candidates.extend(folder.glob("*.exe"))
            for candidate in candidates:
                try:
                    os.startfile(str(candidate))
                    return
                except OSError:
                    continue
        self.message.emit("Приложение найдено в Windows, но путь запуска не определён. Открой его через меню Пуск.")

    def _matching_installed(self, app_id):
        app = next((x for x in self.catalog if x["id"] == app_id), None)
        if not app:
            return []
        tokens = {"steam":["steam"],"epic":["epic games"],"chrome":["google chrome"],"firefox":["mozilla firefox","firefox"],
                  "brave":["brave"],"obs":["obs studio"],"vlc":["vlc media"],"audacity":["audacity"],"blender":["blender"],
                  "gimp":["gimp"],"krita":["krita"],"vscode":["visual studio code"],"python":["python "],
                  "git":["git"],"7zip":["7-zip","7zip"],"sharex":["sharex"],"telegram":["telegram desktop"],
                  "libreoffice":["libreoffice"],"malwarebytes":["malwarebytes"],"visualstudio":["visual studio"],"docker":["docker desktop"],"nodejs":["node.js"],"openjdk":["eclipse temurin","jdk"],"intellij":["intellij idea"],"pycharm":["pycharm"],"androidstudio":["android studio"],"postgresql":["postgresql"],"dbeaver":["dbeaver"],"postman":["postman"],"githubdesktop":["github desktop"],"terminal":["windows terminal"],"powershell":["powershell 7"],"cmake":["cmake"],"golang":["go programming language"],"rust":["rustup"],"dotnet":[".net sdk","microsoft .net"],"sqlitebrowser":["db browser for sqlite","sqlitebrowser"],"php":["php"],"ruby":["ruby"]}
        return [x for x in self.installed if any(t in x["name"].casefold() for t in tokens.get(app_id, []))]


    @Slot(str)
    def installVsCodeExtension(self, extension_id):
        allowed = {
            "ms-python.python", "ms-python.vscode-pylance", "ms-python.debugpy",
            "charliermarsh.ruff", "ms-python.black-formatter",
            "dbaeumer.vscode-eslint", "esbenp.prettier-vscode",
            "ms-vscode.cpptools", "ms-vscode.cmake-tools",
            "redhat.java", "vscjava.vscode-java-pack",
            "ms-dotnettools.csharp", "golang.go", "rust-lang.rust-analyzer",
            "bmewburn.vscode-intelephense-client", "xdebug.php-debug",
            "bradlc.vscode-tailwindcss", "ms-vscode.powershell",
            "mtxr.sqltools", "eamodio.gitlens", "github.vscode-pull-request-github",
            "ms-vscode-remote.remote-containers"
        }
        extension_id = str(extension_id).strip().lower()
        if extension_id not in allowed:
            self.message.emit("Это расширение отсутствует в проверенном каталоге AppHub.")
            return
        if sys.platform != "win32":
            self.message.emit("Установка расширений через AppHub сейчас поддерживается в Windows.")
            return
        candidates = [
            shutil.which("code"),
            str(Path(os.environ.get("LOCALAPPDATA", "")) / "Programs/Microsoft VS Code/bin/code.cmd"),
            str(Path(os.environ.get("ProgramFiles", "C:/Program Files")) / "Microsoft VS Code/bin/code.cmd"),
            str(Path(os.environ.get("ProgramFiles(x86)", "C:/Program Files (x86)")) / "Microsoft VS Code/bin/code.cmd"),
            str(Path(os.environ.get("LOCALAPPDATA", "")) / "Programs/Microsoft VS Code Insiders/bin/code-insiders.cmd")
        ]
        cli = next((p for p in candidates if p and (Path(p).is_file() or shutil.which(p))), None)
        if not cli:
            self.message.emit("Не найден VS Code. Сначала установи Visual Studio Code из раздела «Программирование».")
            return
        try:
            if cli.lower().endswith((".cmd", ".bat")):
                command = f'"{cli}" --install-extension "{extension_id}"'
                subprocess.Popen(["cmd.exe", "/d", "/s", "/c", command],
                                 creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
            else:
                subprocess.Popen([cli, "--install-extension", extension_id],
                                 creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
            self.message.emit("Запущена установка расширения " + extension_id + ". VS Code может открыть окно установки.")
        except Exception as exc:
            self.message.emit("Не удалось запустить установку расширения: " + str(exc))

    @Slot(str)
    def updateApp(self, app_id):
        app = next((x for x in self.catalog if x["id"] == app_id), None)
        if not app or not app.get("package"):
            self.message.emit("Для этой программы нет идентификатора пакета.")
            return
        if sys.platform != "win32":
            self.message.emit("Обновление через winget доступно только в Windows.")
            return
        try:
            subprocess.Popen(["winget","upgrade","--id",app["package"],"--exact",
                              "--accept-source-agreements","--accept-package-agreements"])
            self.message.emit("Запущена проверка/установка обновления через Windows Package Manager.")
        except FileNotFoundError:
            self.message.emit("Не найден winget. Установи App Installer из Microsoft Store или обнови Windows Package Manager.")

    @Slot(str)
    def uninstallCatalogApp(self, app_id):
        matches = self._matching_installed(app_id)
        if not matches:
            self.message.emit("Не удалось сопоставить программу с записью удаления Windows.")
            return
        self.uninstallApp(matches[0]["registryKey"])

    @Slot(str)
    def uninstallApp(self, registry_key):
        item = next((x for x in self.installed if x["registryKey"] == registry_key), None)
        if not item:
            self.message.emit("Программа больше не найдена в списке.")
            return
        command = item.get("uninstall","").strip()
        if not command:
            self.message.emit("У Windows нет зарегистрированной команды удаления для этой программы.")
            return
        try:
            if sys.platform == "win32":
                shell32 = ctypes.windll.shell32
                argc = ctypes.c_int()
                shell32.CommandLineToArgvW.argtypes = [ctypes.c_wchar_p, ctypes.POINTER(ctypes.c_int)]
                shell32.CommandLineToArgvW.restype = ctypes.POINTER(ctypes.c_wchar_p)
                argv = shell32.CommandLineToArgvW(command, ctypes.byref(argc))
                if not argv:
                    raise OSError("Не удалось разобрать команду деинсталляции.")
                try:
                    args = [argv[i] for i in range(argc.value)]
                finally:
                    ctypes.windll.kernel32.LocalFree(argv)
                if args:
                    subprocess.Popen(args)
            else:
                self.message.emit("Удаление поддерживается только в Windows.")
                return
            self.message.emit("Запущен штатный деинсталлятор: " + item["name"])
        except Exception as exc:
            self.message.emit("Не удалось запустить удаление: " + str(exc))

    @Slot()
    def openDownloadsFolder(self):
        try:
            os.startfile(str(DOWNLOADS))
        except Exception as exc:
            self.message.emit(str(exc))

    @Slot()
    def checkUpdates(self):
        if sys.platform != "win32":
            self.message.emit("Проверка обновлений через winget доступна только в Windows.")
            return
        try:
            result = subprocess.run(["winget","upgrade"], capture_output=True, text=True, timeout=60,
                                    creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0))
            output = (result.stdout or result.stderr or "").strip()
            self.message.emit(output[-3500:] if output else "Winget не обнаружил доступных обновлений или не вернул список.")
        except FileNotFoundError:
            self.message.emit("winget не найден. Установи Windows Package Manager.")
        except Exception as exc:
            self.message.emit("Ошибка проверки обновлений: " + str(exc))
