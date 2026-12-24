/* Apresentação exibida pelo Calamares enquanto o ZyOS é copiado para o disco.
   As cores entre arrobas vêm de desktop/theme/tokens.json (linux/configure). */
import QtQuick 2.15
import calamares.slideshow 1.0

Presentation {
    // Sem este fundo, a área em volta do slide fica branca.
    Rectangle {
        anchors.fill: parent
        color: "@base@"
        z: -1
    }
    Slide {
        Rectangle {
            anchors.fill: parent
            color: "@base@"

            Column {
                anchors.centerIn: parent
                width: parent.width * 0.8
                spacing: 18

                Image {
                    source: "zyos-logo.png"
                    width: 160; height: 160
                    fillMode: Image.PreserveAspectFit
                    anchors.horizontalCenter: parent.horizontalCenter
                }
                Text {
                    text: "Instalando o ZyOS"
                    color: "@text@"
                    font.pixelSize: 26
                    width: parent.width
                    horizontalAlignment: Text.AlignHCenter
                }
                Text {
                    text: "O restante é automático e leva alguns minutos. Não desligue o computador."
                    color: "@textSecondary@"
                    font.pixelSize: 15
                    wrapMode: Text.WordWrap
                    width: parent.width
                    horizontalAlignment: Text.AlignHCenter
                }
            }
            Row {
                anchors.bottom: parent.bottom
                anchors.bottomMargin: 24
                anchors.horizontalCenter: parent.horizontalCenter
                spacing: 10

                Rectangle {
                    anchors.verticalCenter: parent.verticalCenter
                    width: 20; height: 2; radius: 1
                    color: "@accent@"
                }
                Text {
                    text: "CEZBYTE"
                    color: "@textSecondary@"
                    font.pixelSize: 13
                    font.weight: Font.DemiBold
                    font.letterSpacing: 4
                }
            }
        }
    }
}
