// Menu iniciar do ZyOS. Usa os modelos do Kicker, os mesmos do Kickoff:
// aplicativos, favoritos, recentes e busca vêm do sistema.
import QtQuick
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import org.kde.plasma.core as PlasmaCore
import org.kde.plasma.plasmoid
import org.kde.plasma.private.kicker as Kicker

PlasmoidItem {
    id: root

    readonly property bool vertical: Plasmoid.formFactor === PlasmaCore.Types.Vertical
    property alias query: runner.query

    readonly property Kicker.RootModel rootModel: Kicker.RootModel {
        autoPopulate: false
        appletInterface: root
        flat: true
        sorted: true
        showAllApps: true
        showAllAppsCategorized: false
        showRecentApps: false
        showRecentDocs: false
        showPowerSession: false
        showFavoritesPlaceholder: true

        Component.onCompleted: {
            favoritesModel.initForClient("org.cezbyte.launcher.favorites.instance-" + Plasmoid.id);
            if (!Plasmoid.configuration.favoritesPortedToKAstats) {
                if (favoritesModel.count < 1) {
                    favoritesModel.portOldFavorites(Plasmoid.configuration.favorites);
                }
                Plasmoid.configuration.favoritesPortedToKAstats = true;
            }
        }
    }

    readonly property Kicker.RunnerModel runnerModel: Kicker.RunnerModel {
        id: runner
        appletInterface: root
        mergeResults: true
        favoritesModel: root.rootModel.favoritesModel
    }

    readonly property Kicker.RecentUsageModel recentModel: Kicker.RecentUsageModel {
        favoritesModel: root.rootModel.favoritesModel
    }

    // As três primeiras linhas são os atalhos do rodapé.
    readonly property Kicker.ComputerModel shortcuts: Kicker.ComputerModel {
        appletInterface: root
        favoritesModel: root.rootModel.favoritesModel
        systemApplications: ["org.kde.dolphin.desktop", "org.kde.konsole.desktop", "systemsettings.desktop"]
    }

    Plasmoid.icon: Plasmoid.configuration.icon
    toolTipMainText: "Menu iniciar"
    toolTipSubText: "Aplicativos, busca e energia"
    preferredRepresentation: compactRepresentation
    fullRepresentation: Menu {
        launcher: root
    }

    compactRepresentation: MouseArea {
        id: button

        property bool wasExpanded: false

        Layout.minimumWidth: root.vertical ? -1 : height
        Layout.minimumHeight: root.vertical ? width : -1
        hoverEnabled: true
        activeFocusOnTab: true
        Accessible.role: Accessible.ButtonMenu
        Accessible.name: "Menu iniciar"
        Accessible.onPressAction: root.expanded = !root.expanded
        Keys.onReturnPressed: root.expanded = !root.expanded
        Keys.onSpacePressed: root.expanded = !root.expanded
        onPressed: wasExpanded = root.expanded
        onClicked: root.expanded = !wasExpanded

        Rectangle {
            anchors.fill: parent
            anchors.margins: Zy.unit
            radius: Zy.control
            color: Kirigami.Theme.textColor
            opacity: button.containsMouse || root.expanded ? 0.10 : 0
            border.width: button.activeFocus ? 2 : 0
            border.color: Kirigami.Theme.highlightColor
            Behavior on opacity { NumberAnimation { duration: Zy.hover; easing.type: Easing.OutCubic } }
        }
        Kirigami.Icon {
            anchors.centerIn: parent
            width: Math.min(parent.width, parent.height) - Zy.unit * 2
            height: width
            source: Plasmoid.icon
            scale: button.pressed ? 0.9 : 1
            Behavior on scale { NumberAnimation { duration: Zy.press; easing.type: Easing.OutCubic } }
        }
    }

    Component.onCompleted: {
        if (Plasmoid.hasOwnProperty("activationTogglesExpanded")) {
            Plasmoid.activationTogglesExpanded = true;
        }
    }
}
