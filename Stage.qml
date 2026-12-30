import QtQuick
import QtQuick.Layouts
import qs.sdk
import qs.reusables

PluginCard {
    id: root

    property var plugin: null
    property bool shown: false
    readonly property var main: plugin.main
    readonly property var one: main.selected
    readonly property var offer: one && one.variants.length > 0 ? one.variants[Math.min(main.variant, one.variants.length - 1)] : null
    readonly property var ready: main.theme
    readonly property bool used: main.inUse(one, main.variant)
    readonly property bool paintable: one !== null && one.kind === "design" && one.paint
    readonly property bool foldable: ready !== null && ready.tint
    readonly property string about: {
        if (!one) return "";
        const parts = [one.author, one.license];
        if (one.kind === "store") parts.push(plugin.t("downloads", "{count} downloads").replace("{count}", one.downloads.toLocaleString(Qt.locale(plugin.shell.locale), "f", 0)));
        if (offer && !ready && offer.size > 0) parts.push(Math.max(1, Math.round(offer.size / 1024)) + " MB");
        return parts.filter(part => part !== "").join(" · ");
    }
    readonly property bool working: main.installing

    signal pickColor(string part)

    component Chips: Flickable {
        id: chips

        property alias model: all.model
        property alias delegate: all.delegate

        implicitHeight: Math.min(flow.implicitHeight, root.plugin.s(96))
        contentHeight: flow.implicitHeight
        boundsBehavior: Flickable.StopAtBounds
        clip: true

        Flow {
            id: flow

            width: parent.width
            layoutDirection: plugin.shell.layoutDirection
            spacing: root.plugin.s(6)

            Repeater {
                id: all
            }
        }
    }

    component Chip: PluginButton {
        property bool on: false

        height: root.plugin.s(28)
        horizontalPadding: root.plugin.s(10)
        maxWidth: root.width - root.plugin.s(32)
        accentColor: on ? root.plugin.theme.mauve : root.plugin.theme.surface1
        textColor: on ? root.plugin.theme.base : root.plugin.theme.text
    }

    component Swatch: Rectangle {
        id: swatch

        property string part: ""
        property string value: ""
        property alias text: label.text

        Layout.fillWidth: true
        Layout.preferredWidth: 1
        implicitHeight: root.plugin.s(32)
        radius: root.plugin.theme.borderRadius
        color: over.containsMouse ? root.plugin.theme.surface2 : root.plugin.theme.surface1

        RowLayout {
            anchors.fill: parent
            anchors.margins: root.plugin.s(8)
            layoutDirection: root.plugin.shell.layoutDirection
            spacing: root.plugin.s(8)

            Rectangle {
                implicitWidth: root.plugin.s(16)
                implicitHeight: implicitWidth
                radius: width / 2
                color: swatch.value
            }

            PluginText {
                id: label

                Layout.fillWidth: true
                horizontalAlignment: root.plugin.shell.textAlignment
                font.pixelSize: root.plugin.s(12)
                elide: Text.ElideRight
            }
        }

        MouseArea {
            id: over

            anchors.fill: parent
            hoverEnabled: true
            cursorShape: Qt.PointingHandCursor
            onClicked: root.pickColor(swatch.part)
        }
    }

    ColumnLayout {
        id: body

        anchors.fill: parent
        anchors.margins: plugin.s(16)
        spacing: plugin.s(12)

        RowLayout {
            Layout.fillWidth: true
            layoutDirection: plugin.shell.layoutDirection
            spacing: plugin.s(8)

            ColumnLayout {
                Layout.fillWidth: true
                spacing: plugin.s(2)

                MarqueeText {
                    Layout.fillWidth: true
                    horizontalAlignment: plugin.shell.textAlignment
                    text: root.one ? root.one.title : plugin.t("name", "Icons")
                    font.pixelSize: plugin.s(18)
                    font.weight: Font.Black
                    active: root.shown
                }

                PluginText {
                    Layout.fillWidth: true
                    horizontalAlignment: plugin.shell.textAlignment
                    text: root.about
                    textFormat: Text.PlainText
                    color: plugin.theme.subtext0
                    font.pixelSize: plugin.s(12)
                    elide: Text.ElideRight
                }
            }

            PluginIconButton {
                visible: root.one !== null && root.one.page !== ""
                icon: "󰏌"
                accentColor: plugin.theme.surface1
                onClicked: plugin.openUrl(root.one.page)
            }

            PluginIconButton {
                visible: !root.used && !root.working && root.ready !== null && root.ready.mine
                icon: "󰆴"
                accentColor: plugin.theme.surface1
                onClicked: root.main.remove(root.one, root.main.variant)
            }
        }

        Item {
            id: view

            readonly property bool photo: root.one !== null && root.one.kind === "store" && root.ready === null
            readonly property string sheet: root.one !== null && root.one.kind === "pick" && root.ready === null ? root.one.preview : ""
            readonly property var keys: {
                if (!root.one || photo) return [];
                const have = sheet !== "" ? root.one.keys : Object.keys(root.main.shapes);
                return root.main.order.filter(key => have.includes(key));
            }
            readonly property real side: Math.min(plugin.s(56), height / 4 - plugin.s(6))

            Layout.fillWidth: true
            Layout.fillHeight: true

            Grid {
                anchors.centerIn: parent
                columns: 5
                layoutDirection: plugin.shell.layoutDirection

                Repeater {
                    model: view.keys

                    Item {
                        id: cell

                        required property string modelData

                        width: view.width / 5
                        height: Math.min(width, view.height / 4)

                        Shape {
                            anchors.centerIn: parent
                            width: view.side
                            height: width
                            plugin: root.plugin
                            file: root.main.shapes[cell.modelData] || ""
                            sheet: view.sheet
                            at: root.main.order.indexOf(cell.modelData)
                        }
                    }
                }
            }

            Photo {
                anchors.fill: parent
                visible: view.photo
                plugin: root.plugin
                source: view.photo ? root.one.image : ""
                whole: true
            }
        }

        Chips {
            id: offers

            Layout.fillWidth: true
            visible: root.one !== null && root.one.variants.length > 1
            model: root.one ? root.one.variants : []
            delegate: Chip {
                required property var modelData
                required property int index

                text: modelData.title
                on: root.main.variant === index
                onClicked: root.main.variant = index
            }
        }

        Chips {
            id: paints

            Layout.fillWidth: true
            visible: root.paintable
            model: root.main.modes
            delegate: Chip {
                required property string modelData

                text: plugin.t("mode_" + modelData, modelData)
                on: root.main.mode === modelData
                onClicked: root.main.setMode(modelData)
            }
        }

        RowLayout {
            Layout.fillWidth: true
            visible: root.paintable && root.main.mode === "custom"
            layoutDirection: plugin.shell.layoutDirection
            spacing: plugin.s(8)

            Repeater {
                model: ["line", "paper", "accent"]

                Swatch {
                    required property string modelData

                    part: modelData
                    value: root.main.custom[modelData]
                    text: plugin.t("color_" + modelData, modelData)
                }
            }
        }

        PluginText {
            Layout.fillWidth: true
            Layout.bottomMargin: -plugin.s(4)
            visible: root.foldable
            horizontalAlignment: plugin.shell.textAlignment
            text: plugin.t("folders", "Folder color")
            color: plugin.theme.subtext0
            font.pixelSize: plugin.s(12)
        }

        Chips {
            Layout.fillWidth: true
            visible: root.foldable
            model: ["original", "accent", "custom"]
            delegate: Chip {
                required property string modelData

                text: plugin.t("folders_" + modelData, modelData)
                on: root.main.folders === modelData
                onClicked: root.main.setFolders(modelData)
            }
        }

        RowLayout {
            Layout.fillWidth: true
            visible: root.foldable && root.main.folders === "custom"

            Swatch {
                part: "folders"
                value: root.main.folderCustom
                text: plugin.t("pick_color", "Pick a color")
            }
        }

        PluginButton {
            readonly property bool back: root.used && root.main.chosen !== null

            enabled: root.one !== null && (root.working || !root.used || back)
            opacity: enabled ? 1 : 0.6
            Layout.fillWidth: true
            Layout.preferredHeight: plugin.s(40)
            maxWidth: body.width
            icon: root.working ? "󰅖" : (back ? "󰕌" : "󰄬")
            text: root.working ? plugin.t("working", "Installing") + (root.main.progress > 0 && root.main.progress < 100 ? " " + root.main.progress + "%" : "") : (back ? plugin.t("restore", "Restore old icons") : (root.used ? plugin.t("in_use", "In use") : plugin.t("use", "Use")))
            accentColor: root.used || root.working ? plugin.theme.surface1 : plugin.theme.mauve
            textColor: root.used || root.working ? plugin.theme.text : plugin.theme.base
            onClicked: {
                if (root.working) root.main.cancel();
                else if (back) root.main.reset();
                else root.main.choose(root.one, root.main.variant);
            }
        }
    }
}
