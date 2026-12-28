import QtQuick
import org.kde.plasma.plasmoid 2.0
import org.kde.plasma.private.battery

WallpaperItem {
    id: root
    BatteryControlModel { id: power }
    readonly property bool desktop: Qt.application.name === "plasmashell"
    readonly property bool locker: Qt.application.name === "kscreenlocker_greet"
    readonly property int mode: configuration.Transition
    readonly property bool onBattery: power.hasInternalBatteries && !power.pluggedIn
    Loader {
        id: session
        active: root.desktop && (root.mode === 2 || root.mode === 3)
        source: active ? "DesktopSession.qml" : ""
    }
    Motion {
        anchors.fill: parent
        clipId: root.locker || (root.desktop && root.mode !== 0) ? root.configuration.Clip : ""
        rate: root.configuration.Rate
        crop: root.configuration.Crop
        framing: root.configuration.Center ? 2 : crop ? 0 : 1
        focal: root.configuration.Focal
        repeatMode: root.configuration.Repeat
        shade: root.locker ? root.configuration.Shade / 100 : 0
        settle: root.desktop && root.mode === 2
        play: !root.configuration.Still && !(root.configuration.Economy && root.onBattery)
              && (root.locker || (root.desktop && session.item && !session.item.paused
                  && (root.mode === 3 || (root.mode === 2 && session.item.landing))))
    }
}
