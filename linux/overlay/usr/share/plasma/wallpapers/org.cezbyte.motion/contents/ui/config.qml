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
    property bool busy: false
    property bool preview: false
    property string error: ""

    Timer {
        interval: 5000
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
            } else if (token === "removed") {
                form.cfg_Clip = ""
            } else if (/^[a-f0-9]{32}-[0-9]{1,3}$/.test(token)) {
                form.cfg_Clip = token
                form.preview = true
            }
        }
    }
    Controls.Label {
        text: "Somente para o bloqueio da sessão. Até 5 segundos em loop silencioso."
        wrapMode: Text.WordWrap
        Layout.fillWidth: true
    }
    RowLayout {
        enabled: !form.busy && Qt.application.name !== "plasmashell"
        Controls.Button {
            text: form.busy ? "Preparando…" : (form.cfg_Clip ? "Substituir vídeo…" : "Escolher vídeo…")
            onClicked: {
                form.busy = true
                form.preview = false
                form.error = ""
                importer.connectSource("/usr/local/bin/zyos-motion")
            }
        }
        Controls.Button {
            text: "Remover clipes…"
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
        play: form.preview && Qt.application.state === Qt.ApplicationActive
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
        Kirigami.FormData.label: "Limite de FPS"
        model: [15, 24, 30]
        currentIndex: model.indexOf(form.cfg_Rate)
        onActivated: index => form.cfg_Rate = model[index]
    }
    Controls.CheckBox {
        checked: form.cfg_Crop
        text: "Preencher a tela com recorte proporcional"
        onToggled: form.cfg_Crop = checked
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
