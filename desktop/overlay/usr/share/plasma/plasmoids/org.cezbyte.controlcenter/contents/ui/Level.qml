// Controle deslizante com ícone, nome e porcentagem.
import QtQuick
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import org.kde.plasma.components as PC3

ColumnLayout {
    id: level

    required property string label
    property string iconName
    property bool muted: false
    property bool canMute: false
    property real current: 0
    property real minimum: 0
    property real maximum: 100
    readonly property int percent: maximum > 0 ? Math.round(100 * current / maximum) : 0

    signal moved(real value)
    signal muteRequested()

    Layout.fillWidth: true
    spacing: 0

    RowLayout {
        Layout.fillWidth: true
        PC3.Label {
            Layout.fillWidth: true
            text: level.label
            textFormat: Text.PlainText
            elide: Text.ElideRight
        }
        PC3.Label {
            text: level.muted ? "Mudo" : level.percent + "%"
            color: Kirigami.Theme.disabledTextColor
        }
    }
    RowLayout {
        Layout.fillWidth: true
        PC3.ToolButton {
            enabled: level.canMute
            opacity: 1
            display: PC3.AbstractButton.IconOnly
            icon.name: level.iconName
            text: level.muted ? "Ativar som" : "Silenciar"
            checkable: false
            onClicked: level.muteRequested()
        }
        PC3.Slider {
            Layout.fillWidth: true
            from: level.minimum
            to: level.maximum
            value: level.current
            stepSize: (to - from) / 100
            opacity: level.muted ? 0.5 : 1
            Accessible.name: level.label
            onMoved: level.moved(value)
        }
    }
}
