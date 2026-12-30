import QtQuick
import QtQuick.Layouts
import Quickshell
import qs.sdk
import qs.reusables

Popup {
    id: root

    readonly property var main: plugin ? plugin.main : null
    readonly property string notice: {
        if (!main || main.shown.length > 0) return "";
        if (main.tab !== "store") return main.query === "" ? "" : plugin.t("nothing", "No icons found");
        if (!main.online) return plugin.t("blocked", "Allow this plugin to run programs and use the internet in its settings");
        if (main.loading) return "";
        return main.unreachable ? plugin.t("unreachable", "The store could not be loaded") : plugin.t("nothing", "No icons found");
    }

    property real introMain: 0
    property real introContent: 0
    property var exitCallback: null

    function startExit(done) {
        exitCallback = done;
        introAnim.stop();
        exitAnim.restart();
    }

    function finishExit() {
        exitCallback();
        if (visible) introAnim.restart();
    }

    onVisibleChanged: {
        introAnim.stop();
        exitAnim.stop();
        introMain = 0;
        introContent = 0;
        if (visible) introAnim.restart();
    }

    Binding {
        target: root.main
        property: "popupShown"
        value: root.shown
        when: root.main !== null
    }

    ParallelAnimation {
        id: introAnim

        NumberAnimation { target: root; property: "introMain"; to: 1; duration: 800; easing.type: Easing.OutExpo }
        SequentialAnimation {
            PauseAnimation { duration: 100 }
            NumberAnimation { target: root; property: "introContent"; to: 1; duration: 700; easing.type: Easing.OutExpo }
        }
    }

    SequentialAnimation {
        id: exitAnim

        ParallelAnimation {
            NumberAnimation { target: root; property: "introContent"; to: 0; duration: 150; easing.type: Easing.InCubic }
            SequentialAnimation {
                PauseAnimation { duration: 50 }
                NumberAnimation { target: root; property: "introMain"; to: 0; duration: 150; easing.type: Easing.InQuart }
            }
        }
        ScriptAction { script: root.finishExit() }
    }

    component Rise: Translate {
        y: root.plugin.s(15) * (1 - root.introContent)
    }

    Loader {
        id: colors

        property string part: ""

        active: part !== ""
        sourceComponent: ColorPickerPopup {
            rootObj: root
            onColorSelected: color => root.main.setCustom(colors.part, root.main.hex(Qt.color(color)))
            onClosed: Qt.callLater(() => colors.part = "")
        }
        onLoaded: item.openWith(part === "folders" ? root.main.folderCustom : root.main.custom[part])
    }

    Loader {
        id: files

        active: false
        sourceComponent: FilePicker {
            rootObj: root
            titleText: root.plugin.t("import_title", "Import an icon theme")
            doneButtonText: root.plugin.t("import", "Import")
            nameFilters: ["*.zip", "*.tar", "*.tar.*", "*.tgz", "*.7z", "*.rar", "index.theme"]
            onFileSelected: path => root.main.importFile(String(path).replace(/^file:\/\//, ""))
            onClosed: Qt.callLater(() => files.active = false)
        }
        onLoaded: item.openWithOptionalPath("")
    }

    PluginCard {
        anchors.fill: parent
        baseColor: root.plugin.theme.base
        opacity: root.introMain
        scale: 0.95 + 0.05 * root.introMain
        transform: Translate { y: root.plugin.s(20) * (1 - root.introMain) }

        Loader {
            anchors.fill: parent
            anchors.margins: root.plugin.s(16)
            active: root.main !== null
            sourceComponent: content
        }
    }

    Component {
        id: content

        RowLayout {
            layoutDirection: plugin.shell.layoutDirection
            spacing: plugin.s(16)

            Stage {
                id: stage

                Layout.preferredWidth: plugin.s(420)
                Layout.fillHeight: true
                plugin: root.plugin
                shown: root.shown
                onPickColor: part => colors.part = part
            }

            ColumnLayout {
                spacing: plugin.s(12)

                RowLayout {
                    Layout.fillWidth: true
                    layoutDirection: plugin.shell.layoutDirection
                    spacing: plugin.s(8)
                    opacity: root.introContent
                    transform: Rise {}

                    ListView {
                        id: tabs

                        Layout.fillWidth: true
                        implicitHeight: plugin.s(32)
                        orientation: ListView.Horizontal
                        layoutDirection: plugin.shell.layoutDirection
                        spacing: plugin.s(6)
                        clip: true
                        model: ["installed", "designs", "picks", "store"]
                        delegate: PluginButton {
                            required property string modelData
                            readonly property bool on: root.main.tab === modelData

                            height: tabs.height
                            maxWidth: plugin.s(170)
                            text: plugin.t("tab_" + modelData, modelData)
                            accentColor: on ? plugin.theme.mauve : plugin.theme.surface0
                            textColor: on ? plugin.theme.base : plugin.theme.text
                            onClicked: {
                                search.clear();
                                root.main.tab = modelData;
                            }
                            onWheel: event => tabs.flick((event.angleDelta.y || event.angleDelta.x) * 6, 0)
                        }
                    }

                    PluginIconButton {
                        icon: "󰈠"
                        accentColor: plugin.theme.surface0
                        enabled: root.main.allowed
                        onClicked: files.active = true
                    }
                }

                RowLayout {
                    Layout.fillWidth: true
                    layoutDirection: plugin.shell.layoutDirection
                    spacing: plugin.s(8)
                    opacity: root.introContent
                    transform: Rise {}

                    PluginInput {
                        id: search

                        Layout.fillWidth: true
                        baseColor: plugin.theme.surface0
                        leadingIcon: "󰍉"
                        showClearButton: true
                        placeholderText: plugin.t("search", "Search icons")
                        text: root.main.query
                        onTextEdited: text => root.main.query = text
                        onCleared: root.main.query = ""
                    }

                    PluginButton {
                        visible: root.main.tab === "store"
                        icon: root.main.newest ? "󰃰" : "󰓎"
                        text: root.main.newest ? plugin.t("newest", "New") : plugin.t("popular", "Popular")
                        accentColor: plugin.theme.surface0
                        onClicked: root.main.newest = !root.main.newest
                    }
                }

                Item {
                    Layout.fillWidth: true
                    Layout.fillHeight: true
                    opacity: root.introContent
                    transform: Rise {}

                    GridView {
                        id: list

                        readonly property int columns: root.main.tab === "store" ? 3 : 2
                        readonly property real gap: plugin.s(8)

                        anchors.fill: parent
                        anchors.rightMargin: -gap
                        anchors.bottomMargin: note.text === "" ? -plugin.s(16) : 0
                        bottomMargin: plugin.s(8)
                        clip: true
                        layoutDirection: plugin.shell.layoutDirection
                        boundsBehavior: Flickable.StopAtBounds
                        cellWidth: Math.floor(width / columns)
                        cellHeight: plugin.s(root.main.tab === "store" ? 184 : 126)
                        model: ScriptModel {
                            objectProp: "id"
                            values: root.main.shown
                        }
                        delegate: Item {
                            id: cell

                            required property var modelData

                            width: list.cellWidth
                            height: list.cellHeight

                            IconCard {
                                width: parent.width - list.gap
                                height: parent.height - list.gap
                                plugin: root.plugin
                                modelData: cell.modelData
                                onChosen: root.main.selected = modelData
                            }
                        }
                        onAtYEndChanged: if (atYEnd && root.main.tab === "store" && count > 0) root.main.find(false)

                        Connections {
                            target: root.main

                            function onTabChanged() { list.positionViewAtBeginning(); }
                        }
                    }

                    LoaderIcon {
                        anchors.centerIn: parent
                        width: plugin.s(48)
                        height: width
                        visible: root.main.tab === "store" && root.main.loading && list.count === 0
                        running: visible && root.shown
                        accentColor: plugin.theme.mauve
                    }

                    PluginText {
                        anchors.centerIn: parent
                        width: parent.width - plugin.s(64)
                        horizontalAlignment: Text.AlignHCenter
                        text: root.notice
                        color: plugin.theme.subtext0
                        wrapMode: Text.Wrap
                    }
                }

                PluginCard {
                    Layout.fillWidth: true
                    visible: note.text !== ""
                    implicitHeight: note.implicitHeight + plugin.s(24)

                    PluginText {
                        id: note

                        anchors.left: parent.left
                        anchors.right: parent.right
                        anchors.verticalCenter: parent.verticalCenter
                        anchors.margins: plugin.s(12)
                        horizontalAlignment: plugin.shell.textAlignment
                        text: {
                            if (!root.main.allowed) return plugin.t("blocked", "Allow this plugin to run programs and use the internet in its settings");
                            return root.main.problem !== "" ? root.main.problem : (stage.used ? root.main.hint : "");
                        }
                        textFormat: Text.PlainText
                        color: root.main.problem !== "" ? plugin.theme.red : plugin.theme.subtext0
                        font.pixelSize: plugin.s(12)
                        wrapMode: Text.Wrap
                    }
                }
            }
        }
    }
}
