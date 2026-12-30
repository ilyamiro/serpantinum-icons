import QtQuick
import QtQuick.Effects
import qs.sdk
import qs.reusables

Item {
    id: root

    property var plugin: null
    property alias source: picture.source
    property color color: plugin.theme.surface1
    property bool whole: false
    readonly property bool ready: picture.status === Image.Ready

    Rectangle {
        id: frame

        anchors.centerIn: parent
        width: root.whole && root.ready ? picture.paintedWidth : root.width
        height: root.whole && root.ready ? picture.paintedHeight : root.height
        radius: root.plugin.theme.borderRadius
        color: root.color
    }

    PluginIcon {
        anchors.centerIn: parent
        visible: !root.ready
        text: "󰠱"
        font.pixelSize: root.plugin.s(28)
        color: root.plugin.theme.subtext0
    }

    BoundedImage {
        id: picture

        anchors.fill: parent
        fillMode: root.whole ? Image.PreserveAspectFit : Image.PreserveAspectCrop
        visible: false
    }

    Item {
        id: mask

        anchors.fill: parent
        visible: false
        layer.enabled: true

        Rectangle {
            anchors.centerIn: parent
            width: frame.width
            height: frame.height
            radius: frame.radius
        }
    }

    MultiEffect {
        anchors.fill: parent
        source: picture
        maskEnabled: true
        maskSource: mask
        maskThresholdMin: 0.5
        maskSpreadAtMin: 1
        opacity: root.ready ? 1 : 0

        Behavior on opacity { NumberAnimation { duration: 200 } }
    }
}
