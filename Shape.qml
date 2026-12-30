import QtQuick
import QtQuick.Window

Image {
    id: root

    property var plugin: null
    property string file: ""
    property string sheet: ""
    property int at: 0
    readonly property int pixels: Math.ceil(width * Screen.devicePixelRatio)

    source: sheet !== "" ? plugin.dir + "previews/" + sheet : (file !== "" ? "file://" + file.split("/").map(encodeURIComponent).join("/") : "")
    sourceClipRect: sheet !== "" ? Qt.rect(at % 5 * 96, Math.floor(at / 5) * 96, 96, 96) : Qt.rect(0, 0, 0, 0)
    sourceSize: sheet !== "" ? undefined : Qt.size(pixels, pixels)
    fillMode: Image.PreserveAspectFit
    retainWhileLoading: true
    asynchronous: true
    mipmap: true
}
