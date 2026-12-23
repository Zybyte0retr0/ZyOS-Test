import QtQuick
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import org.kde.plasma.components as PC3
import org.kde.plasma.private.mpris as Mpris

RowLayout {
    id: media

    readonly property var player: players.currentPlayer
    readonly property bool available: player !== null && player !== undefined && player.canControl
    readonly property bool playing: available && player.playbackStatus === Mpris.PlaybackStatus.Playing

    spacing: Zy.grid

    Mpris.Mpris2Model { id: players }

    Kirigami.Icon {
        implicitWidth: Kirigami.Units.iconSizes.large
        implicitHeight: implicitWidth
        source: media.player?.artUrl ? media.player.artUrl : media.player?.iconName ?? "audio-x-generic"
        fallback: "audio-x-generic"
    }
    ColumnLayout {
        Layout.fillWidth: true
        spacing: 0
        PC3.Label {
            Layout.fillWidth: true
            text: media.player?.track || media.player?.identity || ""
            textFormat: Text.PlainText
            font.weight: Font.DemiBold
            elide: Text.ElideRight
        }
        PC3.Label {
            Layout.fillWidth: true
            visible: text.length > 0
            text: media.player?.artist ?? ""
            textFormat: Text.PlainText
            color: Kirigami.Theme.disabledTextColor
            elide: Text.ElideRight
        }
    }
    PC3.ToolButton {
        display: PC3.AbstractButton.IconOnly
        icon.name: "media-skip-backward-symbolic"
        text: "Faixa anterior"
        enabled: media.player?.canGoPrevious ?? false
        onClicked: media.player.Previous()
    }
    PC3.ToolButton {
        display: PC3.AbstractButton.IconOnly
        icon.name: media.playing ? "media-playback-pause-symbolic" : "media-playback-start-symbolic"
        text: media.playing ? "Pausar" : "Reproduzir"
        enabled: media.playing ? media.player.canPause : media.player?.canPlay ?? false
        onClicked: media.player.PlayPause()
    }
    PC3.ToolButton {
        display: PC3.AbstractButton.IconOnly
        icon.name: "media-skip-forward-symbolic"
        text: "Próxima faixa"
        enabled: media.player?.canGoNext ?? false
        onClicked: media.player.Next()
    }
}
