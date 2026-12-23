import org.kde.plasma.private.brightnesscontrolplugin

Tile {
    NightLightControl { id: night }

    // Sem agendamento configurado não há o que ligar: o bloco abre as Configurações.
    available: night.available
    toggles: night.enabled
    active: night.enabled && night.running && !night.inhibited
    text: "Modo noturno"
    icon.name: active ? "redshift-status-on" : "redshift-status-off"
    status: !night.enabled ? "Configurar" : !active ? "Suspenso" : night.currentTemperature + " K"
    settings: "kcm_nightlight"
    onToggleRequested: night.toggleInhibition()
}
