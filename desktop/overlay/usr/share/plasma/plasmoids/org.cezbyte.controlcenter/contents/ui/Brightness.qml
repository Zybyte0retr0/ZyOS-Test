import QtQuick
import QtQuick.Layouts
import org.kde.plasma.private.brightnesscontrolplugin

ColumnLayout {
    id: light

    readonly property bool available: (screens.isBrightnessAvailable && displays.count > 0) || keyboard.isBrightnessAvailable

    spacing: Zy.grid

    ScreenBrightnessControl {
        id: screens
        isSilent: true
    }
    KeyboardBrightnessControl {
        id: keyboard
        isSilent: true
    }
    Repeater {
        id: displays
        model: screens.displays
        Level {
            required property var model
            label: displays.count > 1 ? "Brilho de " + model.label : "Brilho"
            iconName: "brightness-high-symbolic"
            current: model.brightness
            maximum: model.maxBrightness
            // Evita apagar a tela por completo.
            minimum: Math.min(1, model.maxBrightness)
            onMoved: value => screens.setBrightness(model.displayName, Math.round(value))
        }
    }
    Level {
        visible: keyboard.isBrightnessAvailable
        label: "Luz do teclado"
        iconName: "input-keyboard-brightness-symbolic"
        current: keyboard.brightness
        maximum: keyboard.brightnessMax
        onMoved: value => keyboard.brightness = Math.round(value)
    }
}
