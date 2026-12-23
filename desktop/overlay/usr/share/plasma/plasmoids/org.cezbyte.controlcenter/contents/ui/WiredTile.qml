import org.kde.plasma.networkmanagement as PlasmaNM

Tile {
    PlasmaNM.AvailableDevices { id: devices }
    PlasmaNM.NetworkStatus { id: network }

    available: devices.wiredDeviceAvailable
    toggles: false
    // 4: acesso completo à internet segundo o NetworkManager.
    active: network.connectivity === 4
    text: "Rede"
    icon.name: "network-wired-symbolic"
    status: active ? "Conectada" : "Sem internet"
    settings: "kcm_networkmanagement"
}
