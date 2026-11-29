import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import QtQuick.Window

ApplicationWindow {
    id: root
    objectName: "SaveOrbitWindow"
    width: 1280; height: 800
    minimumWidth: 1000; minimumHeight: 660
    visible: true
    title: "SaveOrbit"
    color: dark ? "#0B1020" : "#F3F6FC"
    property bool dark: bridge.theme === "dark"
    property color surface: dark ? "#151E32" : "#FFFFFF"
    property color ink: dark ? "#F4F7FF" : "#111A2E"
    property color muted: dark ? "#B8C4D9" : "#46546B"
    property color accent: dark ? "#00CDEB" : "#0754D6"
    property color line: dark ? "#34435E" : "#C7D5EA"
    property int page: 0
    property var game: bridge.selected
    property string folderMode: "folder"
    property var keyboardTarget: null
    property bool upper: false
    property bool allowClose: false
    property int filesPage: 0
    function t(key) { let language = bridge.language; return bridge.tr(key) }
    function ensureVisible(item) {
        let parent = item.parent
        while (parent) {
            if (parent.contentY !== undefined && parent.contentHeight !== undefined && parent.contentItem) {
                let pos = item.mapToItem(parent.contentItem, 0, 0)
                if (pos.y < parent.contentY) parent.contentY = pos.y
                else if (pos.y + item.height > parent.contentY + parent.height)
                    parent.contentY = Math.max(0, pos.y + item.height - parent.height)
            }
            parent = parent.parent
        }
    }
    function openKeyboard(field) { keyboardTarget = field; keyboard.open() }
    function openFolder(mode) { folderMode = mode; bridge.browse(bridge.folderPath); foldersDialog.open() }
    function goBack() {
        if (keyboard.opened) keyboard.close()
        else if (filesDialog.opened) filesDialog.close()
        else if (foldersDialog.opened) foldersDialog.close()
        else if (matchDialog.opened) matchDialog.close()
        else if (addDialog.opened) addDialog.close()
        else if (page !== 0) page = 0
        else quitDialog.open()
    }
    onClosing: function(event) {
        if (!allowClose) { event.accepted = false; if (bridge.busy) bridge.cancel(); else quitDialog.open() }
    }
    Shortcut { sequence: "Escape"; onActivated: root.goBack() }
    Shortcut { sequence: "F5"; enabled: !bridge.busy && root.page === 0; onActivated: bridge.scan() }
    Shortcut { sequence: "F11"; onActivated: root.visibility = root.visibility === Window.FullScreen ? Window.Windowed : Window.FullScreen }
    Connections { target: bridge; function onShowCandidates() { matchDialog.open() } }

    component OrbitButton: Button {
        id: button
        property bool primary: false
        property bool compact: false
        activeFocusOnTab: true
        Keys.onReturnPressed: function(event) { if (button.enabled) button.clicked(); event.accepted = true }
        Keys.onEnterPressed: function(event) { if (button.enabled) button.clicked(); event.accepted = true }
        implicitHeight: compact ? 48 : 58
        implicitWidth: Math.max(100, contentItem.implicitWidth + 30)
        font.pixelSize: compact ? 18 : 21
        onActiveFocusChanged: if (activeFocus) Qt.callLater(function() { if (button && button.activeFocus) root.ensureVisible(button) })
        contentItem: Text {
            text: button.text; font: button.font
            color: !button.enabled ? root.muted : button.primary ? (root.dark ? "#071421" : "white") : root.ink
            horizontalAlignment: Text.AlignHCenter; verticalAlignment: Text.AlignVCenter
            elide: Text.ElideRight
        }
        background: Rectangle {
            radius: 12
            color: !button.enabled ? root.surface : button.primary ? root.accent : button.down || button.activeFocus ? (root.dark ? "#233953" : "#DFEBFC") : root.surface
            border.color: button.activeFocus ? root.accent : root.line
            border.width: button.activeFocus ? 3 : 1
            opacity: button.enabled ? 1 : 0.65
        }
    }
    component Heading: Label { color: root.ink; font.pixelSize: 30; font.bold: true; wrapMode: Text.Wrap }
    component Body: Label { color: root.muted; font.pixelSize: 20; wrapMode: Text.Wrap }
    component Field: TextField {
        id: field
        activeFocusOnTab: true
        font.pixelSize: 22; color: root.ink
        implicitHeight: 56; selectByMouse: true
        placeholderTextColor: root.muted
        background: Rectangle { color: root.surface; radius: 10; border.color: field.activeFocus ? root.accent : root.line; border.width: field.activeFocus ? 3 : 1 }
        onActiveFocusChanged: if (activeFocus) Qt.callLater(function() { if (field && field.activeFocus) root.ensureVisible(field) })
        Keys.onReturnPressed: root.openKeyboard(field)
    }
    component Panel: Rectangle { color: root.surface; radius: 18; border.color: root.line; border.width: 1 }

    ColumnLayout {
        anchors.fill: parent; spacing: 0
        Rectangle {
            Layout.fillWidth: true; Layout.preferredHeight: 100; color: root.surface
            RowLayout {
                anchors.fill: parent; anchors.margins: 24; spacing: 16
                Image { source: "../logo.svg"; Layout.preferredWidth: 64; Layout.preferredHeight: 64; sourceSize.width: 128; sourceSize.height: 128 }
                ColumnLayout {
                    spacing: 1
                    Label { text: "Save<span style='color:" + root.accent + "'>Orbit</span>"; textFormat: Text.RichText; color: root.ink; font.pixelSize: 34; font.bold: true }
                    Label { text: "Play anywhere. Continue everywhere."; color: root.muted; font.pixelSize: 16 }
                }
                Item { Layout.fillWidth: true }
                Label { text: "v" + bridge.version; color: root.muted; font.pixelSize: 19 }
                OrbitButton { text: bridge.language === "es" ? "EN" : "ES"; compact: true; implicitWidth: 66; onClicked: bridge.setLanguage(bridge.language === "es" ? "en" : "es") }
            }
        }
        RowLayout {
            Layout.fillWidth: true; Layout.fillHeight: true; spacing: 24
            Layout.margins: 24
            ColumnLayout {
                Layout.preferredWidth: 206; Layout.fillHeight: true; spacing: 12
                OrbitButton { id: gamesNav; objectName: "gamesNav"; Layout.fillWidth: true; text: root.t("games"); primary: root.page === 0; onClicked: root.page = 0 }
                OrbitButton { Layout.fillWidth: true; objectName: "addGameButton"; text: "+ " + root.t("add"); enabled: !bridge.busy; onClicked: { newName.text = ""; addDialog.open() } }
                OrbitButton { Layout.fillWidth: true; text: root.t("settings"); primary: root.page === 1; onClicked: root.page = 1 }
                OrbitButton { Layout.fillWidth: true; text: root.t("updates"); primary: root.page === 2; onClicked: root.page = 2 }
                Item { Layout.fillHeight: true }
                Body { Layout.fillWidth: true; text: bridge.catalogReady ? root.t("catalog_ready") : root.t("catalog_missing"); font.pixelSize: 17 }
                OrbitButton { Layout.fillWidth: true; compact: true; text: root.t("exit"); enabled: !bridge.busy; onClicked: quitDialog.open() }
            }
            StackLayout {
                Layout.fillWidth: true; Layout.fillHeight: true; currentIndex: root.page
                ColumnLayout {
                    spacing: 16
                    RowLayout {
                        Heading { text: root.t("headline"); Layout.fillWidth: true }
                        OrbitButton { text: root.t("discover"); compact: true; enabled: !bridge.busy; onClicked: bridge.discoverGames() }
                    }
                    Body { text: root.t("subtitle") }
                    RowLayout {
                        Layout.fillWidth: true; Layout.fillHeight: true; spacing: 18
                        ScrollView {
                            id: gamesScroll; Layout.preferredWidth: Math.max(240, root.width * 0.25); Layout.fillHeight: true
                            clip: true
                            ColumnLayout {
                                width: gamesScroll.availableWidth; spacing: 12
                                Body { visible: bridge.games.length === 0; text: root.t("none") + "\n\n" + root.t("none_hint"); Layout.fillWidth: true }
                                Repeater {
                                    model: bridge.games
                                    delegate: OrbitButton {
                                        required property var modelData
                                        Layout.fillWidth: true; implicitHeight: 92
                                        primary: modelData.id === root.game.id
                                        text: modelData.name + "\n" + (modelData.manual_path ? root.t("manual_folder") : modelData.title ? root.t("linked") : root.t("not_linked"))
                                        font.pixelSize: 19
                                        onClicked: bridge.selectGame(modelData.id)
                                    }
                                }
                            }
                        }
                        Panel {
                            Layout.fillWidth: true; Layout.fillHeight: true
                            ScrollView {
                                id: detailScroll; anchors.fill: parent; anchors.margins: 20; clip: true
                                ColumnLayout {
                                    width: detailScroll.availableWidth; spacing: 12
                                    Heading { Layout.fillWidth: true; font.pixelSize: 26; text: root.game.name || root.t("select_game") }
                                    Body { Layout.fillWidth: true; text: root.game.title || (root.game.manual_path ? root.t("manual_folder") : root.t("not_linked")); color: root.accent }
                                    Body { visible: !!root.game.binding; text: root.t(root.game.binding || "manual"); Layout.fillWidth: true }
                                    Label { text: root.t(root.game.state || "unscanned"); color: root.accent; font.pixelSize: 22; wrapMode: Text.Wrap; Layout.fillWidth: true }
                                    Body { Layout.fillWidth: true; visible: (root.game.warnings || []).length > 0; text: root.t("warnings") }
                                    OrbitButton { objectName: "viewFiles"; Layout.fillWidth: true; compact: true; text: root.t("view_files") + " · " + (root.game.files || []).length; enabled: (root.game.files || []).length > 0; onClicked: { root.filesPage = 0; filesDialog.open() } }
                                    OrbitButton { Layout.fillWidth: true; text: root.t("search"); primary: true; enabled: !!root.game.id && !bridge.busy; onClicked: bridge.scan() }
                                    OrbitButton { Layout.fillWidth: true; text: root.t("change_link"); enabled: !!root.game.id && !bridge.busy; onClicked: { matchQuery.text = root.game.name || ""; bridge.findLink(matchQuery.text) } }
                                    ColumnLayout {
                                        Layout.fillWidth: true
                                        OrbitButton { Layout.fillWidth: true; compact: true; text: root.t("prefix"); enabled: !!root.game.id && !bridge.busy; onClicked: root.openFolder("prefix") }
                                        OrbitButton { Layout.fillWidth: true; compact: true; text: root.t("install"); enabled: !!root.game.id && !bridge.busy; onClicked: root.openFolder("install") }
                                    }
                                    OrbitButton { Layout.fillWidth: true; compact: true; text: root.t("folder"); enabled: !!root.game.id && !bridge.busy; onClicked: root.openFolder("folder") }
                                    Body {
                                        Layout.fillWidth: true; font.pixelSize: 17
                                        text: [root.game.install, root.game.prefix_override || root.game.prefix].filter(function(x) { return !!x }).join("\n")
                                        wrapMode: Text.WrapAnywhere
                                    }
                                    Body { Layout.fillWidth: true; visible: !!root.game.manual_path; text: root.t("manual_notice"); font.pixelSize: 17 }
                                    Body { visible: !!root.game.scanned_at; text: root.t("last_scan") + ": " + (root.game.scanned_at || ""); font.pixelSize: 16; Layout.fillWidth: true }
                                }
                            }
                        }
                    }
                }
                ScrollView {
                    id: settingsScroll; clip: true
                    ColumnLayout {
                        width: settingsScroll.availableWidth; spacing: 18
                        Heading { text: root.t("settings") }
                        Body { text: root.t("language") }
                        RowLayout {
                            OrbitButton { text: "Español"; primary: bridge.language === "es"; onClicked: bridge.setLanguage("es") }
                            OrbitButton { text: "English"; primary: bridge.language === "en"; onClicked: bridge.setLanguage("en") }
                        }
                        Body { text: root.t("theme") }
                        RowLayout {
                            OrbitButton { text: root.t("dark"); primary: root.dark; onClicked: bridge.setTheme("dark") }
                            OrbitButton { text: root.t("light"); primary: !root.dark; onClicked: bridge.setTheme("light") }
                        }
                        Body { text: root.t("catalog_notice"); Layout.fillWidth: true }
                        OrbitButton { text: root.t("catalog_download"); enabled: !bridge.busy; onClicked: bridge.updateCatalog() }
                        OrbitButton { text: root.t("root"); enabled: !bridge.busy; onClicked: root.openFolder("root") }
                    }
                }
                ScrollView {
                    id: updatesScroll; clip: true
                    ColumnLayout {
                        width: updatesScroll.availableWidth; spacing: 18
                        Heading { text: root.t("updates") }
                        Body { text: root.t("version") + ": " + bridge.version }
                        Body { Layout.fillWidth: true; text: root.t("auto_notice") }
                        Body { Layout.fillWidth: true; text: root.t("preview_notice"); color: root.accent }
                        OrbitButton { text: (bridge.autoCheck ? "✓  " : "○  ") + root.t("auto_check"); onClicked: bridge.setAutoCheck(!bridge.autoCheck) }
                        OrbitButton { text: (bridge.autoInstall ? "✓  " : "○  ") + root.t("auto_install"); onClicked: bridge.setAutoInstall(!bridge.autoInstall) }
                        OrbitButton { text: root.t("update_check"); enabled: !bridge.busy && !bridge.pendingRestart; onClicked: bridge.checkUpdates() }
                        Body { Layout.fillWidth: true; visible: bridge.updateText !== ""; text: bridge.updateText ? root.t(bridge.updateText) + (bridge.updateVersion ? " · " + bridge.updateVersion : "") : "" }
                        Body { Layout.fillWidth: true; visible: bridge.updateAvailable; text: root.t("confirm_install") }
                        OrbitButton { text: root.t("update_install"); primary: true; visible: bridge.updateAvailable; enabled: !bridge.busy; onClicked: bridge.installUpdate() }
                        OrbitButton { text: root.t("rollback"); enabled: !bridge.busy && !bridge.pendingRestart; onClicked: bridge.rollback() }
                    }
                }
            }
        }
        Rectangle {
            Layout.fillWidth: true; Layout.preferredHeight: 82; color: root.surface
            RowLayout {
                anchors.fill: parent; anchors.margins: 18; spacing: 16
                ColumnLayout {
                    Layout.fillWidth: true; spacing: 3
                    Label { text: root.t("readonly"); color: root.muted; font.pixelSize: 16 }
                    Label { text: root.t(bridge.status); color: root.accent; font.pixelSize: 18; elide: Text.ElideRight; Layout.fillWidth: true }
                }
                OrbitButton { text: root.t("cancel"); compact: true; visible: bridge.busy; onClicked: bridge.cancel() }
                Label { text: "A / ↵  " + root.t("select") + "    B / Esc  " + root.t("back") + "    X / F5  " + root.t("search_short"); color: root.ink; font.pixelSize: 17 }
            }
        }
    }

    Dialog {
        id: filesDialog; objectName: "filesDialog"; modal: true; focus: true
        anchors.centerIn: parent; width: Math.min(960, root.width - 64); height: Math.min(660, root.height - 96)
        background: Panel { }
        contentItem: ColumnLayout {
            spacing: 12
            Heading { text: root.t("files") + " · " + (root.game.files || []).length }
            ScrollView {
                id: filesScroll; Layout.fillWidth: true; Layout.fillHeight: true; clip: true
                ColumnLayout {
                    width: filesScroll.availableWidth; spacing: 10
                    Repeater {
                        objectName: "fileRows"
                        model: filesDialog.opened ? Math.min(20, Math.max(0, (root.game.files || []).length - root.filesPage * 20)) : 0
                        delegate: OrbitButton {
                            required property int index
                            objectName: "fileRow-" + index
                            property var file: (root.game.files || [])[root.filesPage * 20 + index] || {path: "", bytes: 0}
                            Layout.fillWidth: true; implicitHeight: 88; font.pixelSize: 18
                            text: file.path + "\n" + file.bytes + " B"
                        }
                    }
                }
            }
            RowLayout {
                OrbitButton { objectName: "filesPrevious"; text: root.t("previous_page"); compact: true; enabled: root.filesPage > 0; onClicked: { root.filesPage--; filesScroll.contentItem.contentY = 0 } }
                Label { text: (root.filesPage + 1) + " / " + Math.max(1, Math.ceil((root.game.files || []).length / 20)); color: root.ink; font.pixelSize: 18 }
                OrbitButton { objectName: "filesNext"; text: root.t("next_page"); compact: true; enabled: (root.filesPage + 1) * 20 < (root.game.files || []).length; onClicked: { root.filesPage++; filesScroll.contentItem.contentY = 0 } }
                OrbitButton { objectName: "filesBack"; text: root.t("back"); compact: true; onClicked: filesDialog.close() }
            }
        }
    }
    Dialog {
        id: addDialog; objectName: "addDialog"; modal: true; focus: true
        anchors.centerIn: parent; width: Math.min(700, root.width - 64)
        background: Panel { }
        contentItem: ColumnLayout {
            spacing: 18
            Heading { text: root.t("add") }
            Field { id: newName; objectName: "newName"; Layout.fillWidth: true; placeholderText: root.t("name") }
            OrbitButton { text: root.t("keyboard"); onClicked: root.openKeyboard(newName) }
            RowLayout {
                OrbitButton { text: root.t("accept"); primary: true; enabled: newName.text.trim().length > 0; onClicked: { bridge.addGame(newName.text); addDialog.close() } }
                OrbitButton { text: root.t("cancel"); onClicked: addDialog.close() }
            }
        }
        onOpened: newName.forceActiveFocus()
    }
    Dialog {
        id: matchDialog; modal: true; focus: true
        anchors.centerIn: parent; width: Math.min(820, root.width - 64); height: Math.min(620, root.height - 110)
        background: Panel { }
        contentItem: ColumnLayout {
            spacing: 12
            Heading { text: root.t("link") }
            RowLayout {
                Field { id: matchQuery; Layout.fillWidth: true; placeholderText: root.t("query") }
                OrbitButton { text: root.t("keyboard"); compact: true; onClicked: root.openKeyboard(matchQuery) }
                OrbitButton { text: root.t("search_short"); compact: true; enabled: !bridge.busy && matchQuery.text.trim().length > 0; onClicked: bridge.findLink(matchQuery.text) }
            }
            Body { visible: bridge.candidates.length === 0; text: root.t("no_match"); Layout.fillWidth: true }
            ScrollView {
                id: matchScroll; Layout.fillWidth: true; Layout.fillHeight: true; clip: true
                ColumnLayout {
                    width: matchScroll.availableWidth; spacing: 10
                    Repeater {
                        model: bridge.candidates
                        delegate: OrbitButton {
                            required property string modelData
                            text: modelData; Layout.fillWidth: true; enabled: !bridge.busy
                            onClicked: { bridge.bindTitle(modelData); matchDialog.close() }
                        }
                    }
                }
            }
            RowLayout {
                OrbitButton { text: root.t("folder"); enabled: !bridge.busy; onClicked: { matchDialog.close(); root.openFolder("folder") } }
                OrbitButton { text: root.t("back"); onClicked: matchDialog.close() }
            }
        }
        onOpened: matchQuery.forceActiveFocus()
    }
    Dialog {
        id: foldersDialog; modal: true; focus: true
        anchors.centerIn: parent; width: Math.min(880, root.width - 64); height: Math.min(660, root.height - 96)
        background: Panel { }
        contentItem: ColumnLayout {
            spacing: 12
            Heading { text: root.t(root.folderMode) }
            RowLayout {
                Field { id: folderPath; text: bridge.folderPath; Layout.fillWidth: true }
                OrbitButton { text: root.t("keyboard"); compact: true; onClicked: root.openKeyboard(folderPath) }
                OrbitButton { text: root.t("open_path"); compact: true; onClicked: bridge.browse(folderPath.text) }
            }
            OrbitButton { id: parentFolder; text: "↑  " + root.t("parent"); onClicked: bridge.browseParent() }
            ScrollView {
                id: folderScroll; Layout.fillWidth: true; Layout.fillHeight: true; clip: true
                ColumnLayout {
                    width: folderScroll.availableWidth; spacing: 8
                    Repeater {
                        model: bridge.folders
                        delegate: OrbitButton {
                            required property var modelData
                            text: modelData.name; Layout.fillWidth: true
                            onClicked: { bridge.browse(modelData.path); parentFolder.forceActiveFocus() }
                        }
                    }
                }
            }
            RowLayout {
                OrbitButton { text: root.t("choose"); primary: true; onClicked: { bridge.useFolder(root.folderMode); foldersDialog.close() } }
                OrbitButton { text: root.t("back"); onClicked: foldersDialog.close() }
            }
        }
        onOpened: parentFolder.forceActiveFocus()
    }
    Dialog {
        id: keyboard; objectName: "keyboardDialog"; modal: true; focus: true
        anchors.centerIn: parent; width: Math.min(960, root.width - 48)
        background: Panel { }
        contentItem: ColumnLayout {
            spacing: 12
            Body { Layout.fillWidth: true; text: root.keyboardTarget ? root.keyboardTarget.text : ""; wrapMode: Text.WrapAnywhere }
            GridLayout {
                columns: 10; Layout.fillWidth: true; columnSpacing: 6; rowSpacing: 6
                Repeater {
                    model: "1234567890qwertyuiopasdfghjklñzxcvbnm_./-:~'()@éáíóú".split("")
                    delegate: OrbitButton {
                        required property string modelData
                        Layout.fillWidth: true; implicitWidth: 56; compact: true
                        text: root.upper ? modelData.toUpperCase() : modelData
                        onClicked: if (root.keyboardTarget) root.keyboardTarget.insert(root.keyboardTarget.cursorPosition, text)
                    }
                }
            }
            RowLayout {
                OrbitButton { text: "⇧"; compact: true; onClicked: root.upper = !root.upper }
                OrbitButton { text: root.t("space"); compact: true; onClicked: if (root.keyboardTarget) root.keyboardTarget.insert(root.keyboardTarget.cursorPosition, " ") }
                OrbitButton { text: root.t("delete"); compact: true; onClicked: if (root.keyboardTarget && root.keyboardTarget.cursorPosition > 0) root.keyboardTarget.remove(root.keyboardTarget.cursorPosition - 1, root.keyboardTarget.cursorPosition) }
                OrbitButton { text: root.t("accept"); compact: true; primary: true; onClicked: keyboard.close() }
            }
        }
    }
    Dialog {
        id: quitDialog; objectName: "quitDialog"; modal: true; focus: true; anchors.centerIn: parent
        width: Math.min(600, root.width - 64); background: Panel { }
        contentItem: ColumnLayout {
            spacing: 20
            Heading { text: root.t("quit_confirm") }
            RowLayout {
                OrbitButton { text: root.t("exit"); enabled: !bridge.busy; onClicked: { root.allowClose = true; Qt.quit() } }
                OrbitButton { text: root.t("back"); primary: true; onClicked: quitDialog.close() }
            }
        }
    }
    Component.onCompleted: gamesNav.forceActiveFocus()
}
