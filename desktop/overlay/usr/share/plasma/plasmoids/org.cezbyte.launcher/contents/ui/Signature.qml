// Assinatura da CEZBYTE: logo oficial e nome. É informação, não controle: não recebe foco nem clique.
import QtQuick
import org.kde.kirigami as Kirigami
import org.kde.plasma.components as PC3

Row {
    spacing: Zy.grid
    Accessible.role: Accessible.StaticText
    Accessible.name: "Desenvolvido por CEZBYTE"

    Kirigami.Icon {
        anchors.verticalCenter: parent.verticalCenter
        width: Kirigami.Units.iconSizes.smallMedium
        height: width
        source: "zyos"
        Accessible.ignored: true
    }
    PC3.Label {
        anchors.verticalCenter: parent.verticalCenter
        text: "CEZBYTE"
        font.pointSize: Kirigami.Theme.smallFont.pointSize
        font.weight: Font.DemiBold
        font.letterSpacing: 3
        color: Kirigami.Theme.disabledTextColor
        Accessible.ignored: true
    }
}
