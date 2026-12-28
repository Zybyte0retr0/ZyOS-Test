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
    readonly property int count: /^[a-f0-9]{32}-([2-9]|[1-9][0-9]|1[0-4][0-9]|150)$/.test(clipId)
                                 ? Number(clipId.split("-")[1]) : 0
    readonly property int limit: [15, 24, 30].includes(rate) ? rate : 15
    readonly property url directory: StandardPaths.writableLocation(StandardPaths.GenericDataLocation)
                                      + "/zyos-motion/" + clipId + "/"
    property int frame: 0
    property bool failed: false
    property bool rendering: false
    readonly property bool active: count > 0 && play && visible && !!Window.window?.visible && !failed

    onClipIdChanged: {
        failed = false
        frame = 0
    }

    Image {
        anchors.fill: parent
        asynchronous: true
        source: "file:///usr/share/wallpapers/ZyOS-BlackGlass/contents/images/2560x1440.jpg"
        fillMode: Image.PreserveAspectCrop
    }

    Image {
        id: current
        anchors.fill: parent
        asynchronous: true
        cache: false
        retainWhileLoading: true
        fillMode: surface.crop ? Image.PreserveAspectCrop : Image.PreserveAspectFit
        source: surface.active ? surface.directory + String(surface.frame + 1).padStart(3, "0") + ".jpg" : ""
        onStatusChanged: if (status === Image.Error) surface.failed = true
    }

    // Sem apresentação de quadros pela janela, não pedir novas imagens.
    Connections {
        target: surface.Window.window
        function onFrameSwapped() {
            if (surface.active) {
                surface.rendering = true
                watchdog.restart()
            }
        }
    }
    Timer {
        id: watchdog
        interval: 450
        onTriggered: surface.rendering = false
    }
    FrameAnimation {
        running: surface.active && surface.rendering
        property real elapsed: 0
        property real position: 0
        property int stalls: 0
        onRunningChanged: {
            elapsed = 0
            position = 0
            stalls = 0
        }
        onTriggered: {
            const step = 1 / surface.limit
            elapsed += Math.min(frameTime, step)
            if (elapsed < step) return
            elapsed -= step
            if (current.status === Image.Loading) {
                if (++stalls >= 5) surface.failed = true
                return
            }
            stalls = 0
            position = (position + 30 * step) % surface.count
            surface.frame = Math.floor(position)
        }
    }
}
