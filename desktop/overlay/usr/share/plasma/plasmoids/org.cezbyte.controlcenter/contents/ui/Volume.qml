import QtQuick
import QtQuick.Layouts
import org.kde.kitemmodels as KItemModels
import org.kde.plasma.components as PC3
import org.kde.plasma.private.volume

ColumnLayout {
    id: sound

    readonly property var sink: PreferredDevice.sink
    readonly property bool available: Context.state === Context.State.Ready && sink !== null && sink.name !== "auto_null"

    spacing: 0

    SinkModel { id: sinks }
    PulseObjectFilterModel {
        id: outputs
        filterOutInactiveDevices: true
        filterVirtualDevices: true
        sourceModel: sinks
    }
    Level {
        label: "Volume"
        iconName: AudioIcon.forVolume(percent, muted, "") + "-symbolic"
        canMute: true
        muted: sound.sink?.muted ?? false
        current: sound.sink?.volume ?? 0
        maximum: PulseAudio.NormalVolume
        onMoved: value => {
            sound.sink.volume = value;
            sound.sink.muted = value === 0;
        }
        onMuteRequested: sound.sink.muted = !sound.sink.muted
    }
    PC3.ComboBox {
        Layout.fillWidth: true
        visible: outputs.count > 1
        model: outputs
        textRole: "Description"
        displayText: sound.sink?.description ?? ""
        Accessible.name: "Saída de som"
        onActivated: index => {
            const role = outputs.KItemModels.KRoleNames.role("PulseObject");
            outputs.data(outputs.index(index, 0), role).default = true;
        }
    }
}
