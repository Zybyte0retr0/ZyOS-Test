// Central de controle do ZyOS. Cada módulo usa a mesma interface do Plasma que o
// miniaplicativo nativo usa e só aparece quando o recurso existe na máquina.
import QtQuick
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import org.kde.plasma.core as PlasmaCore
import org.kde.plasma.plasmoid

PlasmoidItem {
    id: root

    readonly property bool vertical: Plasmoid.formFactor === PlasmaCore.Types.Vertical

    Plasmoid.icon: "zyos-control-center"
    toolTipMainText: "Central de controle"
    toolTipSubText: "Rede, som, brilho e bateria"
    preferredRepresentation: compactRepresentation
    // Rede e brilho respondem depois de carregar; prontos antes do primeiro clique,
    // o popup já abre na altura certa.
    preloadFullRepresentation: true
    fullRepresentation: Panel {
        applet: root
    }

    compactRepresentation: MouseArea {
        id: button

        property bool wasExpanded: false

        Layout.minimumWidth: root.vertical ? -1 : Kirigami.Units.iconSizes.medium + Zy.grid
        Layout.minimumHeight: root.vertical ? Kirigami.Units.iconSizes.medium + Zy.grid : -1
        hoverEnabled: true
        activeFocusOnTab: true
        Accessible.role: Accessible.ButtonMenu
        Accessible.name: "Central de controle"
        Accessible.onPressAction: root.expanded = !root.expanded
        Keys.onReturnPressed: root.expanded = !root.expanded
        Keys.onSpacePressed: root.expanded = !root.expanded
        onPressed: wasExpanded = root.expanded
        onClicked: root.expanded = !wasExpanded

        Rectangle {
            anchors.fill: parent
            anchors.topMargin: Zy.unit
            anchors.bottomMargin: Zy.unit
            radius: Zy.control
            color: Kirigami.Theme.textColor
            opacity: button.containsMouse || root.expanded ? 0.10 : 0
            Behavior on opacity { NumberAnimation { duration: Zy.hover; easing.type: Easing.OutCubic } }
        }
        Rectangle {
            anchors.fill: parent
            anchors.margins: Zy.unit
            radius: Zy.control
            color: "transparent"
            border.width: button.activeFocus ? 2 : 0
            border.color: Kirigami.Theme.highlightColor
        }
        // Dois controles deslizantes desenhados na cor do texto do painel.
        Column {
            anchors.centerIn: parent
            spacing: 5
            Repeater {
                model: [0.68, 0.18]
                Rectangle {
                    required property real modelData
                    width: 18
                    height: 2
                    radius: 1
                    color: Kirigami.Theme.textColor
                    Rectangle {
                        x: parent.width * parent.modelData - 1
                        anchors.verticalCenter: parent.verticalCenter
                        width: 6
                        height: 6
                        radius: 3
                        color: root.expanded ? Kirigami.Theme.highlightColor : Kirigami.Theme.textColor
                    }
                }
            }
        }
    }
}
