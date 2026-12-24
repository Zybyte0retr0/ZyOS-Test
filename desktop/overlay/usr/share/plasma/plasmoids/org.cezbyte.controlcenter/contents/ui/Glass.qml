// Gerado por desktop/theme/generate.py. Lâmina de vidro: luz no topo e borda clara.
import QtQuick
import org.kde.kirigami as Kirigami

Rectangle {
    id: glass
    property real strength: 1
    property bool focused: false
    readonly property color light: Kirigami.Theme.textColor
    radius: Zy.card
    border.width: focused ? 2 : 1
    border.color: focused ? Kirigami.Theme.highlightColor : Qt.alpha(light, 0.14)
    gradient: Gradient {
        GradientStop { position: 0; color: Qt.alpha(glass.light, 0.11 * glass.strength) }
        GradientStop { position: 1; color: Qt.alpha(glass.light, 0.045 * glass.strength) }
    }
    Rectangle {
        // Reflexo de um pixel, só na parte reta da borda superior.
        visible: !glass.focused
        anchors { top: parent.top; left: parent.left; right: parent.right; leftMargin: glass.radius; rightMargin: glass.radius }
        height: 1
        gradient: Gradient {
            orientation: Gradient.Horizontal
            GradientStop { position: 0; color: "transparent" }
            GradientStop { position: 0.5; color: Qt.alpha(glass.light, 0.38) }
            GradientStop { position: 1; color: "transparent" }
        }
    }
}
