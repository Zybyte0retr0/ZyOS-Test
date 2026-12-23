import org.kde.bluezqt as BluezQt

Tile {
    readonly property var manager: BluezQt.Manager
    readonly property int connected: manager.connectedDevices.length

    available: manager.operational && (manager.adapters.length > 0 || manager.bluetoothBlocked)
    active: manager.bluetoothOperational
    text: "Bluetooth"
    icon.name: active ? "network-bluetooth-symbolic" : "network-bluetooth-inactive-symbolic"
    status: !active ? "Desligado" : connected === 0 ? "Nenhum aparelho" : connected === 1 ? manager.connectedDevices[0].name : connected + " aparelhos"
    settings: "kcm_bluetooth"
    onToggleRequested: {
        const enable = !active;
        manager.bluetoothBlocked = !enable;
        for (const adapter of manager.adapters) {
            adapter.powered = enable;
        }
    }
}
