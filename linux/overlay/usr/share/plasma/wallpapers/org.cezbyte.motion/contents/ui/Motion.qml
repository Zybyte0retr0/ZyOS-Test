import QtQuick
import QtCore

Rectangle {
    id: surface
    color: "black"
    clip: true
    required property string clipId
    required property int rate
    required property bool crop
    required property bool play
    property int framing: crop ? 0 : 1
    property int focal: 50
    property int repeatMode: 0
    property bool settle: false
    property real shade: 0
    property url stock: "file:///usr/share/zyos/motion/"
    property url fallback: "file:///usr/share/wallpapers/ZyOS-BlackGlass/contents/images/2560x1440.jpg"
    readonly property bool legacy: /^[a-f0-9]{32}-([2-9]|[1-9][0-9]|1[0-4][0-9]|150)$/.test(clipId)
    readonly property bool libraryClip: /^[a-f0-9]{32}-v7$/.test(clipId)
    readonly property bool original: ["horizon","carbon","eclipse","gold","orbit"].includes(clipId)
    readonly property string base: libraryClip ? StandardPaths.writableLocation(StandardPaths.GenericDataLocation)
        + "/zyos-motion/" + clipId + "/" : ""
    readonly property url file: original ? stock + clipId + ".mp4" : libraryClip ? base+"video.mp4" : ""
    readonly property url poster: original ? stock + clipId + ".jpg" : libraryClip ? base+"poster.jpg" : ""
    readonly property bool active: legacy ? !!old.item?.active : streaming.active && !failed
    readonly property int frame: old.item?.frame ?? 0
    readonly property bool failed: legacy ? !!old.item?.failed : posterImage.status === Image.Error || broken
    readonly property bool shown: visible && !!Window.window?.visible
    property bool broken: false
    property bool ended: false
    onClipIdChanged: { broken = false; ended = false }
    onPlayChanged: if (play) ended = false

    Image {
        anchors.fill: parent
        source: surface.fallback
        asynchronous: true
        fillMode: Image.PreserveAspectCrop
    }
    Loader {
        id: old
        anchors.fill: parent
        active: surface.legacy
        sourceComponent: Legacy {
            clipId: surface.clipId
            rate: surface.rate
            crop: surface.crop
            play: surface.play
        }
    }
    // The same proportional canvas is used for the poster and for video.
    Item {
        id: canvas
        readonly property real aspect: posterImage.sourceSize.width / Math.max(1,posterImage.sourceSize.height)
        readonly property bool cover: surface.framing === 0
        width: cover ? Math.max(parent.width, parent.height * aspect) : parent.width
        height: parent.height
        x: (parent.width-width)*Math.min(1,Math.max(0,surface.focal/100))
        Rectangle {
            anchors.fill: parent
            color: "black"
            visible: posterImage.status === Image.Ready
        }
        Image {
            id: posterImage
            source: surface.poster
            asynchronous: true
            cache: false
            anchors.centerIn: parent
            width: surface.framing === 2 ? Math.min(sourceSize.width, parent.width) : parent.width
            height: surface.framing === 2 ? Math.min(sourceSize.height, parent.height) : parent.height
            fillMode: canvas.cover ? Image.PreserveAspectCrop : Image.PreserveAspectFit
        }
        Loader {
            id: streaming
            asynchronous: true
            anchors.fill: posterImage
            active: surface.play && surface.shown && !surface.ended && !surface.broken
                    && posterImage.status === Image.Ready && (surface.libraryClip || surface.original)
            source: active ? "Stream.qml" : ""
            onLoaded: {
                item.sourceUrl = Qt.binding(() => surface.file)
                item.cover = Qt.binding(() => canvas.cover)
                item.repeatMode = Qt.binding(() => surface.repeatMode)
                item.settle = Qt.binding(() => surface.settle)
            }
            Connections {
                target: streaming.item
                function onUnavailable() { surface.broken = true }
                function onFinished() { surface.ended = true }
            }
        }
    }
    Rectangle {
        anchors.fill: parent
        opacity: Math.min(.85, Math.max(0, surface.shade))
        color: "black"
    }
}
