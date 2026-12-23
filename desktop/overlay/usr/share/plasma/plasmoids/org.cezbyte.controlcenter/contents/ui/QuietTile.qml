import QtQuick
import org.kde.notificationmanager as NotificationManager

Tile {
    id: quiet

    NotificationManager.Settings { id: notifications }

    // Reavalia o prazo quando ele vence com a central aberta.
    property date now: new Date()
    readonly property bool timed: !isNaN(notifications.notificationsInhibitedUntil.getTime()) && notifications.notificationsInhibitedUntil > now
    Timer {
        interval: 30000
        repeat: true
        running: quiet.visible
        onTriggered: quiet.now = new Date()
    }

    active: timed || notifications.notificationsInhibitedByApplication
    text: "Não perturbe"
    icon.name: active ? "notifications-disabled-symbolic" : "notifications-symbolic"
    status: active ? "Ligado" : "Desligado"
    settings: "kcm_notifications"
    onToggleRequested: {
        if (active) {
            notifications.notificationsInhibitedUntil = undefined;
            notifications.revokeApplicationInhibitions();
        } else {
            // Mesmo recurso do Plasma: vale até ser desligado.
            const until = new Date();
            until.setFullYear(until.getFullYear() + 1);
            notifications.notificationsInhibitedUntil = until;
        }
        notifications.save();
        now = new Date();
    }
}
