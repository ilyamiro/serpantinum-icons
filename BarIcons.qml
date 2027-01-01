import QtQuick
import qs.sdk

BarFace {
    id: root

    onClicked: root.togglePopup("icons")

    PluginIcon {
        text: "󰠱"
        font.pixelSize: root.s(16)
        color: plugin.theme.accentColor(plugin.setting("barAccent", "text"))
    }
}
