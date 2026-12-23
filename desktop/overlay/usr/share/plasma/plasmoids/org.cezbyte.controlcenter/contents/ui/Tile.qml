// Controle liga/desliga com estado em texto. Amarelo indica ligado.
import QtQuick
import QtQuick.Layouts
import QtQuick.Templates as T
import org.kde.kirigami as Kirigami
import org.kde.plasma.components as PC3

T.AbstractButton {
    id: tile

    property bool available: true
    property bool active: false
    property string status: ""
    // Módulo das Configurações aberto pela seta.
    property string settings: ""
    // Sem estado ligável, o bloco inteiro abre as Configurações.
    property bool toggles: true

    signal toggleRequested()
    signal settingsRequested()

    Layout.fillWidth: true
    Layout.preferredWidth: 1
    implicitHeight: Kirigami.Units.gridUnit * 3.2
    padding: Zy.grid
    hoverEnabled: true
    focusPolicy: Qt.StrongFocus
    Accessible.role: toggles ? Accessible.CheckBox : Accessible.Button
    Accessible.checkable: toggles
    Accessible.checked: active
    Accessible.name: text
    Accessible.description: status
    Accessible.onPressAction: clicked()
    onClicked: toggles ? toggleRequested() : settingsRequested()
    Keys.onReturnPressed: clicked()

    background: Rectangle {
        radius: Zy.card
        color: Qt.alpha(Kirigami.Theme.textColor, tile.down ? 0.16 : tile.hovered ? 0.12 : 0.07)
        border.width: tile.visualFocus ? 2 : 1
        border.color: tile.visualFocus ? Kirigami.Theme.highlightColor : Qt.alpha(Kirigami.Theme.textColor, 0.10)
        Behavior on color { ColorAnimation { duration: Zy.hover } }
    }

    contentItem: RowLayout {
        spacing: Zy.grid

        Rectangle {
            Layout.leftMargin: Zy.unit
            implicitWidth: Kirigami.Units.gridUnit * 1.9
            implicitHeight: implicitWidth
            radius: width / 2
            color: tile.active ? Kirigami.Theme.highlightColor : Qt.alpha(Kirigami.Theme.textColor, 0.12)
            scale: tile.down ? 0.92 : 1
            Behavior on color { ColorAnimation { duration: Zy.hover } }
            Behavior on scale { NumberAnimation { duration: Zy.press; easing.type: Easing.OutCubic } }
            Kirigami.Icon {
                anchors.centerIn: parent
                width: Kirigami.Units.iconSizes.small
                height: width
                isMask: true
                color: tile.active ? Kirigami.Theme.highlightedTextColor : Kirigami.Theme.textColor
                source: tile.icon.name
            }
        }
        ColumnLayout {
            Layout.fillWidth: true
            spacing: 0
            PC3.Label {
                Layout.fillWidth: true
                text: tile.text
                font.weight: Font.DemiBold
                elide: Text.ElideRight
            }
            PC3.Label {
                Layout.fillWidth: true
                text: tile.status
                textFormat: Text.PlainText
                color: Kirigami.Theme.disabledTextColor
                font.pointSize: Kirigami.Theme.smallFont.pointSize
                elide: Text.ElideRight
            }
        }
        PC3.ToolButton {
            visible: tile.toggles && tile.settings.length > 0
            implicitWidth: Kirigami.Units.gridUnit * 1.6
            implicitHeight: implicitWidth
            display: PC3.AbstractButton.IconOnly
            icon.name: "go-next-symbolic"
            text: "Configurar " + tile.text
            PC3.ToolTip { text: parent.text }
            onClicked: tile.settingsRequested()
        }
    }
}
