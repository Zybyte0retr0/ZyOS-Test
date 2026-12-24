// Aplicativo em grade (ícone sobre o nome) ou em linha (ícone, nome e descrição).
import QtQuick
import QtQuick.Layouts
import QtQuick.Templates as T
import org.kde.kirigami as Kirigami
import org.kde.plasma.components as PC3

T.ItemDelegate {
    id: item

    required property var model
    required property int index
    required property Item menu
    property bool tile: false
    property bool showDescription: false
    readonly property Flickable view: ListView.view ?? GridView.view
    readonly property bool current: (ListView.isCurrentItem || GridView.isCurrentItem) && (activeFocus || menu?.searching)

    function launch() {
        if (view.model.trigger(index, "", null)) {
            menu.launcher.expanded = false;
        }
    }

    hoverEnabled: true
    focusPolicy: Qt.StrongFocus
    text: model.display ?? ""
    implicitHeight: tile ? Kirigami.Units.gridUnit * 6 : Kirigami.Units.gridUnit * 2.4
    Accessible.role: Accessible.ListItem
    Accessible.name: text
    Accessible.description: model.description ?? ""
    Accessible.onPressAction: launch()
    onClicked: {
        view.currentIndex = index;
        launch();
    }
    Keys.onReturnPressed: launch()
    Keys.onEnterPressed: launch()
    Keys.onMenuPressed: menu.openActions(item)

    TapHandler {
        acceptedButtons: Qt.RightButton
        onTapped: point => menu.openActions(item, point.position)
    }
    DragHandler {
        id: drag
        target: null
        enabled: item.model.url !== undefined && String(item.model.url).length > 0
        onActiveChanged: menu.drag(item, active)
    }

    background: Rectangle {
        radius: Zy.control
        color: Qt.alpha(Kirigami.Theme.textColor, item.down ? 0.16 : item.hovered || item.current ? 0.10 : 0)
        border.width: item.current ? 2 : 0
        border.color: Kirigami.Theme.highlightColor
        Behavior on color { ColorAnimation { duration: Zy.hover } }
    }

    contentItem: GridLayout {
        columns: item.tile ? 1 : 2
        rowSpacing: Zy.unit
        columnSpacing: Zy.unit * 3
        scale: item.down ? 0.97 : 1
        Behavior on scale { NumberAnimation { duration: Zy.press; easing.type: Easing.OutCubic } }

        Kirigami.Icon {
            Layout.alignment: Qt.AlignCenter
            Layout.leftMargin: item.tile ? 0 : Zy.grid
            Layout.topMargin: item.tile ? Zy.grid : 0
            implicitWidth: item.tile ? Kirigami.Units.iconSizes.large : Kirigami.Units.iconSizes.medium
            implicitHeight: implicitWidth
            source: item.model.decoration
        }
        ColumnLayout {
            Layout.fillWidth: true
            Layout.fillHeight: item.tile
            Layout.margins: item.tile ? Zy.unit : 0
            spacing: 0

            PC3.Label {
                Layout.fillWidth: true
                Layout.fillHeight: item.tile
                horizontalAlignment: item.tile ? Text.AlignHCenter : Text.AlignLeft
                verticalAlignment: item.tile ? Text.AlignTop : Text.AlignVCenter
                text: item.text
                textFormat: Text.PlainText
                wrapMode: item.tile ? Text.Wrap : Text.NoWrap
                maximumLineCount: item.tile ? 2 : 1
                elide: Text.ElideRight
                font.pointSize: item.tile ? Kirigami.Theme.smallFont.pointSize : Kirigami.Theme.defaultFont.pointSize
            }
            PC3.Label {
                Layout.fillWidth: true
                visible: item.showDescription && text.length > 0 && text !== item.text
                text: item.model.description ?? ""
                textFormat: Text.PlainText
                elide: Text.ElideRight
                color: Kirigami.Theme.disabledTextColor
                font.pointSize: Kirigami.Theme.smallFont.pointSize
            }
        }
    }
}
