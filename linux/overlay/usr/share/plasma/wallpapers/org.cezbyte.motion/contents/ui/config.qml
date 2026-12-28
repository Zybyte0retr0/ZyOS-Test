import QtQuick
import QtQuick.Controls as Controls
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import org.kde.plasma.plasma5support as Support

Kirigami.FormLayout {
    id: form
    twinFormLayouts: parentLayout
    property alias formLayout: form
    property var configDialog
    property string cfg_Clip: ""
    property int cfg_Rate: 15
    property bool cfg_Crop: true
    property bool cfg_Economy: true
    property bool cfg_Center: false
    property int cfg_Focal: 50
    property int cfg_Repeat: 0
    property int cfg_Transition: 0
    property int cfg_Shade: 0
    property bool cfg_Still: false
    property bool busy: false
    property bool preview: false
    property string error: ""

    Timer {
        interval: 60000
        running: form.preview
        onTriggered: form.preview = false
    }
    onVisibleChanged: if (!visible) preview = false

    // Comandos fixos. O caminho escolhido nunca é passado ao shell ou ao bloqueio.
    Support.DataSource {
        id: importer
        engine: "executable"
        onNewData: (name, result) => {
            if (result["exit code"] === undefined) return
            disconnectSource(name)
            form.busy = false
            const token = String(result.stdout).trim()
            if (result["exit code"] !== 0) {
                form.error = "Falha na preparação do vídeo."
            } else if (token === "removed" || token === "default") {
                form.cfg_Clip = ""
                form.cfg_Transition = 0
                form.cfg_Shade = 0
                form.cfg_Still = false
                form.cfg_Center = false
                form.cfg_Focal = 50
                form.cfg_Repeat = 0
                form.cfg_Rate = 15
                form.cfg_Economy = true
                form.cfg_Crop = true
            } else if (/^(?:[a-f0-9]{32}-(?:[0-9]{1,3}|v7)|horizon|carbon|eclipse|gold|orbit)$/.test(token)) {
                form.cfg_Clip = token
                form.preview = true
            }
        }
    }
    Controls.Label {
        text: "Escolha o fundo desta tela. Para continuidade, selecione o mesmo clipe no bloqueio e na área de trabalho."
        wrapMode: Text.WordWrap
        Layout.fillWidth: true
    }
    RowLayout {
        enabled: !form.busy
        Controls.Button {
            text: form.busy ? "Preparando…" : ("Galeria e editor…")
            onClicked: {
                form.busy = true
                form.preview = false
                form.error = ""
                importer.connectSource("/usr/local/bin/zyos-motion")
            }
        }
        Controls.Button {
            text: "Apagar cópias…"
            onClicked: {
                form.busy = true
                form.preview = false
                form.error = ""
                importer.connectSource("/usr/local/bin/zyos-motion --remove")
            }
        }
    }
    Motion {
        id: sample
        visible: !!form.cfg_Clip
        Layout.preferredWidth: Kirigami.Units.gridUnit * 15
        Layout.preferredHeight: Kirigami.Units.gridUnit * 8
        clipId: form.cfg_Clip
        rate: form.cfg_Rate
        crop: form.cfg_Crop
        framing: form.cfg_Center ? 2 : form.cfg_Crop ? 0 : 1
        focal: form.cfg_Focal
        repeatMode: form.cfg_Repeat
        shade: form.cfg_Shade / 100
        play: !form.cfg_Still && form.preview && Qt.application.state === Qt.ApplicationActive
    }
    Controls.Label {
        visible: text !== ""
        text: sample.failed ? "Clipe indisponível. Escolha outro vídeo." : form.error
    }
    Controls.Button {
        visible: !!form.cfg_Clip
        text: form.preview ? "Parar prévia" : "Pré-visualizar"
        onClicked: form.preview = !form.preview
    }
    Controls.ComboBox {
        Kirigami.FormData.label: "Após desbloquear"
        model: ["Clássico · Black Glass", "Continuidade · quadro escolhido", "Cinematográfico · desacelerar", "Contínuo · animar desktop", "Desempenho · imagem direta"]
        currentIndex: form.cfg_Transition
        onActivated: index => form.cfg_Transition = index
    }
    Controls.ComboBox {
        Kirigami.FormData.label: "Repetição"
        model: ["Loop", "Suavizar com o quadro estático", "Reproduzir uma vez"]
        currentIndex: form.cfg_Repeat
        onActivated: index => form.cfg_Repeat = index
    }
    Controls.ComboBox {
        visible: /^[a-f0-9]{32}-[0-9]+$/.test(form.cfg_Clip)
        Kirigami.FormData.label: "FPS · clipes anteriores"
        model: [15, 24, 30]
        currentIndex: model.indexOf(form.cfg_Rate)
        onActivated: index => form.cfg_Rate = model[index]
    }
    Controls.ComboBox {
        Kirigami.FormData.label: "Enquadramento"
        model: ["Preencher proporcionalmente", "Ajustar", "Centralizar"]
        currentIndex: form.cfg_Center ? 2 : form.cfg_Crop ? 0 : 1
        onActivated: index => { form.cfg_Center = index === 2; form.cfg_Crop = index === 0 }
    }
    Controls.Slider {
        visible: form.cfg_Crop
        Kirigami.FormData.label: "Foco horizontal"
        from: 0
        to: 100
        value: form.cfg_Focal
        onMoved: form.cfg_Focal = Math.round(value)
    }
    Controls.Slider {
        Kirigami.FormData.label: "Escurecer bloqueio"
        from: 0
        to: 85
        value: form.cfg_Shade
        onMoved: form.cfg_Shade = Math.round(value)
    }
    Controls.CheckBox {
        checked: form.cfg_Still
        text: "Reduzir movimento · apenas imagem"
        onToggled: form.cfg_Still = checked
    }
    Controls.CheckBox {
        checked: form.cfg_Economy
        text: "Usar imagem estática na bateria"
        onToggled: form.cfg_Economy = checked
    }
    Controls.Label {
        text: "Para restaurar o fundo original, selecione Imagem e aplique."
        wrapMode: Text.WordWrap
        Layout.fillWidth: true
    }
}
