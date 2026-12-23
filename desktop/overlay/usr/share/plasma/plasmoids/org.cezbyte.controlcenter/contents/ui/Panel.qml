import QtQuick
import QtQuick.Layouts
import org.kde.kcmutils as KCMUtils
import org.kde.kirigami as Kirigami
import org.kde.plasma.components as PC3
import org.kde.plasma.private.sessions as Sessions

FocusScope {
    id: panel

    required property var applet

    Layout.minimumWidth: Kirigami.Units.gridUnit * 20
    Layout.preferredWidth: Kirigami.Units.gridUnit * 22
    Layout.maximumWidth: Kirigami.Units.gridUnit * 26
    // O popup só lê a altura preferida ao abrir. O mínimo o faz crescer quando
    // um módulo, como o brilho, responde depois.
    readonly property real fit: Math.min(body.implicitHeight + Zy.grid * 2, Screen.desktopAvailableHeight - Kirigami.Units.gridUnit * 3)
    Layout.minimumHeight: fit
    Layout.preferredHeight: fit
    Layout.maximumHeight: fit

    function openSettings(module) {
        KCMUtils.KCMLauncher.openSystemSettings(module);
        applet.expanded = false;
    }

    Keys.onEscapePressed: applet.expanded = false

    // Uma falha ou ausência em um módulo não derruba os outros.
    component Module: Loader {
        readonly property bool shown: status === Loader.Ready && item.available
        visible: shown
        Layout.fillWidth: true
        Layout.preferredWidth: 1
    }
    component Card: Rectangle {
        property alias content: module.source
        readonly property alias shown: module.shown
        visible: shown
        Layout.fillWidth: true
        implicitHeight: module.implicitHeight + Zy.group * 2
        radius: Zy.card
        color: Qt.alpha(Kirigami.Theme.textColor, 0.07)
        border.width: 1
        border.color: Qt.alpha(Kirigami.Theme.textColor, 0.10)
        Loader {
            id: module
            readonly property bool shown: status === Loader.Ready && item.available
            anchors.fill: parent
            anchors.margins: Zy.group
        }
    }

    Connections {
        target: panel.applet
        function onExpandedChanged() {
            if (panel.applet.expanded) {
                entrance.restart();
            }
        }
    }

    PC3.ScrollView {
        anchors.fill: parent
        anchors.margins: Zy.grid
        PC3.ScrollBar.horizontal.policy: PC3.ScrollBar.AlwaysOff
        contentWidth: availableWidth

        ColumnLayout {
            id: body
            width: parent.width
            spacing: Zy.grid

            transform: Translate { id: slide }
            ParallelAnimation {
                id: entrance
                NumberAnimation { target: slide; property: "y"; from: Zy.group; to: 0; duration: Zy.enter; easing.type: Easing.OutCubic }
                NumberAnimation { target: body; property: "opacity"; from: 0; to: 1; duration: Zy.enter; easing.type: Easing.OutCubic }
            }

            GridLayout {
                Layout.fillWidth: true
                columns: 2
                rowSpacing: Zy.grid
                columnSpacing: Zy.grid
                Repeater {
                    model: ["WiredTile.qml", "WifiTile.qml", "BluetoothTile.qml", "NightTile.qml", "QuietTile.qml"]
                    Module {
                        id: slot
                        required property string modelData
                        source: modelData
                        Connections {
                            target: slot.item
                            function onSettingsRequested() { panel.openSettings(slot.item.settings); }
                        }
                    }
                }
            }
            Card { content: "Volume.qml" }
            Card { content: "Brightness.qml" }
            Card { content: "Media.qml" }
            Card { content: "Battery.qml" }

            RowLayout {
                Layout.fillWidth: true
                Sessions.SessionManagement { id: session }
                PC3.ToolButton {
                    text: "Configurações"
                    icon.name: "configure-symbolic"
                    onClicked: panel.openSettings("")
                }
                Item { Layout.fillWidth: true }
                PC3.ToolButton {
                    visible: session.canLock
                    display: PC3.AbstractButton.IconOnly
                    text: "Bloquear"
                    icon.name: "system-lock-screen-symbolic"
                    PC3.ToolTip { text: parent.text }
                    onClicked: {
                        panel.applet.expanded = false;
                        session.lock();
                    }
                }
                PC3.ToolButton {
                    display: PC3.AbstractButton.IconOnly
                    text: "Encerrar"
                    icon.name: "system-shutdown-symbolic"
                    PC3.ToolTip { text: parent.text }
                    onClicked: {
                        panel.applet.expanded = false;
                        session.requestLogoutPrompt();
                    }
                }
            }
        }
    }
}
