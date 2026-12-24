// Gerado por desktop/theme/generate.py. Altere tokens.json.
pragma Singleton

import QtQuick
import org.kde.kirigami as Kirigami

QtObject {
    readonly property int unit: 4
    readonly property int grid: 8
    readonly property int group: 16
    readonly property int control: 8
    readonly property int card: 12
    readonly property int popup: 16
    // Acompanha a velocidade de animação do sistema: 0 desliga o movimento.
    readonly property real pace: Kirigami.Units.longDuration / 200
    readonly property int press: Math.round(90 * pace)
    readonly property int hover: Math.round(120 * pace)
    readonly property int enter: Math.round(220 * pace)
    readonly property int exit: Math.round(160 * pace)
    readonly property color danger: "#E63946"
}
