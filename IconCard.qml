import QtQuick
import QtQuick.Layouts
import qs.sdk
import qs.reusables

PluginCard {
    id: root

    required property var modelData
    property var plugin: null
    readonly property var main: plugin.main
    readonly property bool picked: main.selected !== null && main.selected.kind === modelData.kind && main.selected.id === modelData.id
    readonly property bool used: (modelData.variants.length === 0 ? main.inUse(modelData, 0) : modelData.variants.some((one, at) => main.inUse(modelData, at)))
    readonly property bool fromStore: modelData.kind === "store"
    readonly property string about: {
        if (fromStore) return plugin.t("downloads", "{count} downloads").replace("{count}", modelData.downloads.toLocaleString(Qt.locale(plugin.shell.locale), "f", 0));
        return modelData.author;
    }

    signal chosen()

    baseColor: picked ? plugin.theme.surface1 : (area.containsMouse ? Qt.tint(plugin.theme.surface0, Qt.alpha(plugin.theme.surface1, 0.5)) : plugin.theme.surface0)

    Behavior on baseColor { ColorAnimation { duration: 150 } }

    MouseArea {
        id: area

        anchors.fill: parent
        hoverEnabled: true
        cursorShape: Qt.PointingHandCursor
        onClicked: root.chosen()
    }

    ColumnLayout {
        anchors.fill: parent
        anchors.margins: plugin.s(root.fromStore ? 8 : 12)
        spacing: plugin.s(8)

        Item {
            id: view

            Layout.fillWidth: true
            Layout.fillHeight: true

            Loader {
                anchors.fill: parent
                active: root.fromStore
                sourceComponent: photo
            }

            Loader {
                anchors.fill: parent
                active: !root.fromStore
                sourceComponent: strip
            }
        }

        ColumnLayout {
            Layout.fillWidth: true
            Layout.leftMargin: plugin.s(root.fromStore ? 4 : 0)
            Layout.rightMargin: Layout.leftMargin
            Layout.bottomMargin: Layout.leftMargin
            spacing: plugin.s(1)

            MarqueeText {
                Layout.fillWidth: true
                horizontalAlignment: plugin.shell.textAlignment
                text: root.modelData.title
                color: root.used ? plugin.theme.mauve : plugin.theme.text
                font.pixelSize: plugin.s(13)
                font.bold: true
                active: area.containsMouse
            }

            PluginText {
                Layout.fillWidth: true
                horizontalAlignment: plugin.shell.textAlignment
                text: root.about
                textFormat: Text.PlainText
                color: plugin.theme.subtext0
                font.pixelSize: plugin.s(11)
                elide: Text.ElideRight
            }
        }
    }

    Component {
        id: strip

        Row {
            id: row

            readonly property var keys: ["folder", "browser", "chat", "music", "image", "files", "settings", "video", "text", "archive"].filter(key => root.modelData.keys.includes(key)).slice(0, 5)
            readonly property real side: Math.min(height, plugin.s(40))

            layoutDirection: plugin.shell.layoutDirection

            Repeater {
                model: row.keys

                Item {
                    id: cell

                    required property string modelData

                    width: row.width / 5
                    height: row.height

                    Shape {
                        anchors.centerIn: parent
                        width: row.side
                        height: width
                        plugin: root.plugin
                        file: root.modelData.shapes ? root.modelData.shapes[cell.modelData] : ""
                        sheet: root.modelData.preview || ""
                        at: root.main.order.indexOf(cell.modelData)
                    }
                }
            }
        }
    }

    Component {
        id: photo

        Photo {
            plugin: root.plugin
            source: root.modelData.image
            color: root.picked ? root.plugin.theme.surface2 : root.plugin.theme.surface1
        }
    }
}
