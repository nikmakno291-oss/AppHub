import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import QtQuick.Window

ApplicationWindow {
    id: window
    width: 1440
    height: 900
    minimumWidth: 1050
    minimumHeight: 680
    visible: true
    title: "AppHub 1.1.0"
    color: "#11151c"

    property string currentPage: "Главная"
    property string searchText: ""
    property string noticeText: "Добро пожаловать в AppHub"
    property var selectedApp: null

    Connections {
        target: backend
        function onMessage(message) { noticeText = message; noticeTimer.restart() }
        function onDownloadProgress(appId, percent) { noticeText = "Загрузка " + appId + ": " + percent + "%" }
        function onDownloadFinished(appId, path) { noticeText = "Загрузка завершена: " + path }
        function onDownloadFailed(appId, error) { noticeText = "Ошибка: " + error }
    }
    Timer { id: noticeTimer; interval: 6500; onTriggered: noticeText = "AppHub готов к работе" }

    RowLayout {
        anchors.fill: parent
        spacing: 0

        Rectangle {
            Layout.preferredWidth: 245
            Layout.fillHeight: true
            color: "#171e29"
            ColumnLayout {
                anchors.fill: parent
                anchors.margins: 18
                spacing: 8
                Text { text: "AppHub"; color: "#8bcfff"; font.pixelSize: 32; font.bold: true }
                Text { text: "WINDOWS APP MANAGER"; color: "#8192a5"; font.pixelSize: 10; font.letterSpacing: 1.5 }
                Rectangle { Layout.fillWidth: true; height: 1; color: "#2b3542"; Layout.topMargin: 14; Layout.bottomMargin: 10 }
                Repeater {
                    model: [
                        ["⌂","Главная"],["▦","Каталог"],["🎮","Игры"],["💻","Программы"],
                        ["↓","Загрузки"],["✓","Установлено"],["↻","Обновить"],["▣","Удалить"],["★","Избранное"]
                    ]
                    delegate: Button {
                        required property var modelData
                        Layout.fillWidth: true
                        text: modelData[0] + "   " + modelData[1]
                        height: 43
                        flat: true
                        highlighted: currentPage === modelData[1]
                        contentItem: Text { text: parent.text; color: parent.highlighted ? "white" : "#b8c5d3"; font.pixelSize: 14; verticalAlignment: Text.AlignVCenter; leftPadding: 12 }
                        background: Rectangle { radius: 6; color: parent.highlighted ? "#29465f" : (parent.hovered ? "#222e3c" : "transparent") }
                        onClicked: { currentPage = modelData[1]; searchText = "" }
                    }
                }
                Item { Layout.fillHeight: true }
                Button {
                    Layout.fillWidth: true
                    text: "⚙   Настройки"
                    flat: true
                    onClicked: settingsDialog.open()
                }
                Text { text: "VERSION 1.1.0 • QML EDITION"; color: "#6f8194"; font.pixelSize: 9 }
            }
        }

        ColumnLayout {
            Layout.fillWidth: true
            Layout.fillHeight: true
            spacing: 0
            Rectangle {
                Layout.fillWidth: true
                height: 76
                color: "#151c26"
                RowLayout {
                    anchors.fill: parent
                    anchors.leftMargin: 28
                    anchors.rightMargin: 28
                    Text { text: currentPage; color: "white"; font.pixelSize: 24; font.bold: true }
                    Item { Layout.fillWidth: true }
                    TextField {
                        id: searchField
                        Layout.preferredWidth: 320
                        placeholderText: "Поиск приложений..."
                        onTextChanged: searchText = text.toLowerCase()
                        color: "white"
                        background: Rectangle { color: "#252f3b"; radius: 7; border.color: "#394858" }
                    }
                    Button { text: "⟳"; onClicked: backend.refreshInstalled() }
                }
            }

            Rectangle {
                Layout.fillWidth: true
                Layout.fillHeight: true
                color: "#11151c"
                ColumnLayout {
                    anchors.fill: parent
                    anchors.margins: 26
                    spacing: 16

                    Rectangle {
                        visible: currentPage === "Главная"
                        Layout.fillWidth: true
                        Layout.preferredHeight: 175
                        radius: 10
                        gradient: Gradient { GradientStop { position: 0; color: "#23435e" } GradientStop { position: 1; color: "#192c40" } }
                        RowLayout {
                            anchors.fill: parent
                            anchors.margins: 25
                            ColumnLayout {
                                Text { text: "ТВОЙ ЦЕНТР ПРОГРАММ"; color: "#9ed8ff"; font.bold: true; font.pixelSize: 11 }
                                Text { text: "Устанавливай.\nОбновляй. Управляй."; color: "white"; font.pixelSize: 27; font.bold: true }
                                Text { text: "Загрузки, библиотека и программы Windows — в одном месте."; color: "#c3d4e2"; font.pixelSize: 12 }
                            }
                            Item { Layout.fillWidth: true }
                            Text { text: "APPHUB"; color: "#ffffff"; opacity: 0.10; font.pixelSize: 58; font.bold: true }
                        }
                    }

                    RowLayout {
                        Layout.fillWidth: true
                        visible: currentPage === "Установлено" || currentPage === "Удалить"
                        Text { text: "Найдено программ: " + backend.installedModel.rowCount(); color: "#9aabba" }
                        Item { Layout.fillWidth: true }
                        Button { text: "Обновить список"; onClicked: backend.refreshInstalled() }
                    }
                    RowLayout {
                        Layout.fillWidth: true
                        visible: currentPage === "Обновить"
                        Text { text: "Проверка обновлений через Windows Package Manager"; color: "#9aabba" }
                        Item { Layout.fillWidth: true }
                        Button { text: "Проверить обновления"; onClicked: backend.checkUpdates() }
                    }

                    GridView {
                        id: grid
                        Layout.fillWidth: true
                        Layout.fillHeight: true
                        cellWidth: Math.max(250, Math.floor(width / Math.max(1, Math.floor(width / 290))))
                        cellHeight: 250
                        clip: true
                        model: currentPage === "Установлено" || currentPage === "Удалить" ? backend.installedModel : backend.appsModel
                        delegate: Rectangle {
                            required property string name
                            required property string appId
                            required property string category
                            required property string description
                            required property string icon
                            required property string version
                            required property string publisher
                            required property bool installed
                            required property bool downloadable
                            required property bool downloaded
                            required property string status
                            width: grid.cellWidth - 12
                            height: grid.cellHeight - 12
                            radius: 9
                            color: "#1c2530"
                            border.color: "#2c3947"
                            visible: {
                                let searchOk = !searchText || (name + " " + category + " " + description).toLowerCase().includes(searchText)
                                let pageOk = currentPage === "Главная" || currentPage === "Каталог" || currentPage === "Установлено" || currentPage === "Удалить" || currentPage === "Обновить" || (currentPage === "Игры" ? category === "Игры" : currentPage === "Программы" ? category !== "Игры" : true)
                                return searchOk && pageOk && (currentPage !== "Обновить" || installed)
                            }
                            ColumnLayout {
                                anchors.fill: parent
                                anchors.margins: 14
                                spacing: 8
                                RowLayout {
                                    Layout.fillWidth: true
                                    Rectangle {
                                        width: 54; height: 54; radius: 9; color: "#2b3948"
                                        Image { anchors.fill: parent; anchors.margins: 8; source: icon; fillMode: Image.PreserveAspectFit; visible: icon.toString().startsWith("http") }
                                        Text { anchors.centerIn: parent; text: "◈"; color: "#a9d9f7"; font.pixelSize: 26; visible: !icon.toString().startsWith("http") }
                                    }
                                    Item { Layout.fillWidth: true }
                                    Text { text: installed ? "УСТАНОВЛЕНО" : "APPHUB"; color: installed ? "#8bd7ad" : "#7892aa"; font.pixelSize: 9; font.bold: true }
                                }
                                Text { text: name; color: "white"; font.pixelSize: 16; font.bold: true; wrapMode: Text.WordWrap; Layout.fillWidth: true }
                                Text { text: category + (version ? " • " + version : ""); color: "#91a2b3"; font.pixelSize: 11 }
                                Text { text: description; color: "#aab7c4"; font.pixelSize: 11; wrapMode: Text.WordWrap; maximumLineCount: 2; elide: Text.ElideRight; Layout.fillWidth: true; Layout.fillHeight: true }
                                RowLayout {
                                    Layout.fillWidth: true
                                    Button {
                                        visible: currentPage === "Удалить"
                                        text: "Удалить"
                                        onClicked: { selectedApp = {id:appId, name:name}; uninstallDialog.registryKey = appId; uninstallDialog.appName = name; uninstallDialog.open() }
                                    }
                                    Button {
                                        visible: currentPage === "Установлено" || (currentPage !== "Удалить" && installed)
                                        text: "Открыть"
                                        onClicked: backend.openInstalled(appId)
                                    }
                                    Button {
                                        visible: currentPage === "Обновить" && installed
                                        text: "Обновить"
                                        onClicked: backend.updateApp(appId)
                                    }
                                    Button {
                                        visible: currentPage !== "Установлено" && currentPage !== "Удалить" && currentPage !== "Обновить" && !installed
                                        text: downloaded ? "Установить" : "Скачать"
                                        highlighted: true
                                        onClicked: downloaded ? backend.openDownloaded(appId) : backend.downloadApp(appId)
                                    }
                                    Button {
                                        visible: currentPage !== "Установлено" && currentPage !== "Удалить" && currentPage !== "Обновить" && installed
                                        text: "Установлено"
                                        enabled: false
                                    }
                                }
                            }
                        }
                    }
                    Text {
                        Layout.fillWidth: true
                        text: noticeText
                        color: "#8ca0b3"
                        wrapMode: Text.Wrap
                        maximumLineCount: 2
                        elide: Text.ElideRight
                    }
                }
            }
        }
    }

    Dialog {
        id: uninstallDialog
        property string registryKey: ""
        property string appName: ""
        title: "Удаление программы"
        modal: true
        anchors.centerIn: parent
        standardButtons: Dialog.Yes | Dialog.No
        contentItem: Text { text: "Запустить штатное удаление программы «" + uninstallDialog.appName + "»?"; color: "white"; wrapMode: Text.Wrap; padding: 18 }
        onAccepted: { backend.uninstallApp(registryKey); Qt.callLater(backend.refreshInstalled) }
    }

    Dialog {
        id: settingsDialog
        title: "Настройки AppHub"
        modal: true
        anchors.centerIn: parent
        standardButtons: Dialog.Close
        contentItem: ColumnLayout {
            width: 430
            spacing: 12
            Text { text: "AppHub 1.1.0 • QML Edition"; color: "white"; font.pixelSize: 20; font.bold: true }
            Text { text: "Загрузки сохраняются в папке AppData\\Local\\AppHub\\Downloads."; color: "#aab7c4"; wrapMode: Text.Wrap }
            Button { text: "Открыть папку загрузок"; onClicked: backend.openDownloadsFolder() }
            Button { text: "Повторно найти установленные программы"; onClicked: backend.refreshInstalled() }
        }
    }
}
