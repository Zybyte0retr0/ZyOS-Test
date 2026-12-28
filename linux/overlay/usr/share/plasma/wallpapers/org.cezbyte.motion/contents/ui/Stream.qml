import QtQuick
import QtMultimedia
import org.cezbyte.motion 1.0

Item {
    id: stream
    property url sourceUrl
    property bool cover: true
    property int repeatMode: 0
    property bool settle: false
    readonly property bool software: GraphicsInfo.api === GraphicsInfo.Software
    property bool painted: false
    signal unavailable()
    signal finished()

    // One silent decoder, created only while the surface actually needs motion.
    MediaPlayer {
        id: player
        source: stream.sourceUrl
        videoOutput: stream.software ? raster.sink : nativeVideo
        loops: stream.repeatMode === 2 || stream.settle ? 1 : MediaPlayer.Infinite
        onSourceChanged: {
            stream.painted = false
            if (source.toString()) play()
        }
        onErrorOccurred: stream.unavailable()
        onMediaStatusChanged: if (mediaStatus === MediaPlayer.EndOfMedia) stream.finished()
    }
    Item {
        id: video
        anchors.fill: parent
        VideoOutput {
            id: nativeVideo
            anchors.fill: parent
            visible: !stream.software
            fillMode: stream.cover ? VideoOutput.PreserveAspectCrop : VideoOutput.PreserveAspectFit
        }
        RasterVideo {
            id: raster
            anchors.fill: parent
            visible: stream.software
            cover: stream.cover
        }
        opacity: !stream.painted ? 0 : stream.settle ? fade
            : stream.repeatMode === 1 && player.duration > 800
                ? Math.min(1, player.position/260, (player.duration-player.position)/260) : 1
        property real fade: 1
        Behavior on opacity { NumberAnimation { duration: 140 } }
        Connections {
            // A continuous JS connection boxes every QVideoFrame. Only
            // observe the first one; the sink itself handles all others.
            target: stream.painted ? null : stream.software ? raster.sink : nativeVideo.videoSink
            function onVideoFrameChanged() {
                if (!stream.painted) {
                    stream.painted = true
                    if (stream.settle) landing.start()
                }
            }
        }
    }
    SequentialAnimation {
        id: landing
        ParallelAnimation {
            NumberAnimation { target: player; property: "playbackRate"; from: 1; to: .25; duration: 1050 }
            SequentialAnimation {
                PauseAnimation { duration: 470 }
                NumberAnimation { target: video; property: "fade"; to: 0; duration: 550 }
            }
        }
        PauseAnimation { duration: 160 }
        ScriptAction { script: stream.finished() }
    }
    Timer {
        interval: 4500
        running: !stream.painted
        onTriggered: stream.unavailable()
    }
    Component.onDestruction: player.stop()
}
