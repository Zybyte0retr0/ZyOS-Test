// Assinatura tipográfica da CEZBYTE. É texto, não controle: não recebe foco nem clique.
import QtQuick
import org.kde.kirigami as Kirigami
import org.kde.plasma.components as PC3

Row {
    spacing: Zy.grid
    Accessible.role: Accessible.StaticText
    Accessible.name: "Desenvolvido por CEZBYTE"

    Rectangle {
        anchors.verticalCenter: parent.verticalCenter
        width: Zy.group
        height: 2
        radius: 1
        color: Kirigami.Theme.highlightColor
    }
    PC3.Label {
        text: "CEZBYTE"
        font.pointSize: Kirigami.Theme.smallFont.pointSize
        font.weight: Font.DemiBold
        font.letterSpacing: 3
        color: Kirigami.Theme.disabledTextColor
        Accessible.ignored: true
    }
}
