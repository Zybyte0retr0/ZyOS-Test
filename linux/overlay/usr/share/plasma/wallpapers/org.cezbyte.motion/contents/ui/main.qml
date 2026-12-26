import QtQuick
import org.kde.plasma.plasmoid 2.0
import org.kde.plasma.private.battery

WallpaperItem {
    id: root
    BatteryControlModel { id: power }

    Motion {
        anchors.fill: parent
        clipId: Qt.application.name === "kscreenlocker_greet" ? root.configuration.Clip : ""
        rate: root.configuration.Rate
        crop: root.configuration.Crop
        play: !root.configuration.Economy || !power.hasInternalBatteries || power.pluggedIn
    }
}
