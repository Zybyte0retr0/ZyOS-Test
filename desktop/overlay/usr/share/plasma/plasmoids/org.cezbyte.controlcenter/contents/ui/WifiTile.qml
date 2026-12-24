import org.kde.plasma.networkmanagement as PlasmaNM

Tile {
    id: wifi

    readonly property bool allowed: !PlasmaNM.Configuration.airplaneModeEnabled && radios.wirelessHwEnabled

    PlasmaNM.EnabledConnections { id: radios }
    PlasmaNM.AvailableDevices { id: devices }
    PlasmaNM.Handler { id: handler }
    PlasmaNM.WirelessStatus { id: network }

    available: devices.wirelessDeviceAvailable
    enabled: allowed
    active: allowed && radios.wirelessEnabled
    text: "Wi-Fi"
    icon.name: active ? "network-wireless-symbolic" : "network-wireless-disconnected-symbolic"
    status: !radios.wirelessHwEnabled ? "Bloqueado pelo aparelho" : !active ? "Desligado" : network.wifiSSID || "Sem conexão"
    settings: "kcm_networkmanagement"
    onToggleRequested: handler.enableWireless(!active)
}
