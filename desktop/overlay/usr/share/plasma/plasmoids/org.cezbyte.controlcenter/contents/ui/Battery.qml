import QtQuick
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import org.kde.plasma.components as PC3
import org.kde.plasma.private.battery
import org.kde.plasma.private.batterymonitor

ColumnLayout {
    id: energy

    readonly property bool hasProfiles: profiles.profiles.length > 0
    readonly property bool available: battery.hasBatteries || hasProfiles
    readonly property var names: ({ "power-saver": "Economia", "balanced": "Equilibrado", "performance": "Desempenho" })

    spacing: Zy.unit

    BatteryControlModel { id: battery }
    PowerProfilesControl {
        id: profiles
        isSilent: true
    }
    RowLayout {
        Layout.fillWidth: true
        visible: battery.hasBatteries
        Kirigami.Icon {
            implicitWidth: Kirigami.Units.iconSizes.small
            implicitHeight: implicitWidth
            source: battery.pluggedIn ? "battery-full-charging-symbolic" : battery.percent < 20 ? "battery-low-symbolic" : "battery-good-symbolic"
        }
        PC3.Label {
            Layout.fillWidth: true
            text: "Bateria"
        }
        PC3.Label {
            text: battery.percent + "%" + (battery.pluggedIn ? ", na tomada" : "")
            color: battery.percent < 10 && !battery.pluggedIn ? Kirigami.Theme.negativeTextColor : Kirigami.Theme.disabledTextColor
        }
    }
    RowLayout {
        Layout.fillWidth: true
        visible: energy.hasProfiles
        spacing: Zy.unit
        Repeater {
            model: energy.hasProfiles ? profiles.profiles : []
            PC3.Button {
                required property string modelData
                Layout.fillWidth: true
                checkable: true
                autoExclusive: true
                checked: profiles.activeProfile === modelData
                text: energy.names[modelData] ?? modelData
                onClicked: profiles.setProfile(modelData)
            }
        }
    }
}
