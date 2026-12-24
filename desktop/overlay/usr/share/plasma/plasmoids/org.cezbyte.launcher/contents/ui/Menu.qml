import QtQuick
import QtQuick.Layouts
import org.kde.coreaddons as KCoreAddons
import org.kde.kcmutils as KCMUtils
import org.kde.kirigami as Kirigami
import org.kde.plasma.components as PC3
import org.kde.plasma.extras as PlasmaExtras
import org.kde.plasma.private.sessions as Sessions

FocusScope {
    id: sheet

    required property var launcher
    readonly property bool searching: search.text.length > 0
    property bool allApps: false
    readonly property int columns: 6
    readonly property Item page: searching ? results : allApps ? list : pinned

    Layout.minimumWidth: Kirigami.Units.gridUnit * 30
    Layout.preferredWidth: Kirigami.Units.gridUnit * 34
    Layout.maximumWidth: Kirigami.Units.gridUnit * 40
    Layout.minimumHeight: Kirigami.Units.gridUnit * 24
    Layout.preferredHeight: Math.min(Kirigami.Units.gridUnit * 34, Screen.desktopAvailableHeight - Kirigami.Units.gridUnit * 3)
    Layout.maximumHeight: Kirigami.Units.gridUnit * 40

    function reset() {
        search.clear();
        allApps = false;
        pinned.currentIndex = 0;
        list.currentIndex = 0;
        list.positionViewAtBeginning();
        search.forceActiveFocus();
    }

    // Seta para baixo sai da busca e entra na lista visível.
    function enter() {
        if (page.count > 0) {
            page.currentIndex = Math.max(0, page.currentIndex);
            page.forceActiveFocus();
        }
    }

    function openActions(item, position) {
        const model = item.view.model;
        const favorites = launcher.rootModel.favoritesModel;
        const id = item.model.favoriteId;
        let entries = item.model.hasActionList ? Array.from(item.model.actionList) : [];
        if (id && favorites.enabled) {
            const pinnedNow = favorites.isFavorite(id);
            if (entries.length > 0) {
                entries.push({ type: "separator" });
            }
            entries.push({ text: pinnedNow ? "Desafixar do menu iniciar" : "Fixar no menu iniciar",
                           icon: pinnedNow ? "window-unpin" : "window-pin", pin: !pinnedNow, favoriteId: id });
        }
        if (entries.length === 0) {
            return;
        }
        actions.source = model;
        actions.row = item.index;
        context.visualParent = item;
        actions.model = entries;
        if (position) {
            context.open(position.x, position.y);
        } else {
            context.openRelative();
        }
    }

    function drag(item, active) {
        if (!active) {
            dragSource.Drag.active = false;
            return;
        }
        item.contentItem.grabToImage(image => {
            dragSource.Drag.imageSource = image.url;
            dragSource.Drag.mimeData = { "text/uri-list": [item.model.url] };
            dragSource.Drag.active = true;
        });
    }

    Connections {
        target: sheet.launcher
        function onExpandedChanged() {
            if (sheet.launcher.expanded) {
                sheet.reset();
                entrance.restart();
            }
        }
    }
    Component.onCompleted: {
        launcher.rootModel.refresh();
        reset();
    }

    // Digitar em qualquer lugar continua a busca.
    Keys.onPressed: event => {
        if (event.text.length > 0 && event.text >= " " && !(event.modifiers & (Qt.ControlModifier | Qt.AltModifier | Qt.MetaModifier))) {
            search.forceActiveFocus();
            search.insert(search.length, event.text);
            event.accepted = true;
        }
    }
    Keys.onEscapePressed: event => {
        if (searching) {
            search.clear();
            search.forceActiveFocus();
        } else if (allApps) {
            allApps = false;
            search.forceActiveFocus();
        } else {
            launcher.expanded = false;
        }
    }

    Item {
        id: dragSource
        Drag.dragType: Drag.Automatic
    }

    PlasmaExtras.Menu {
        id: context
        placement: PlasmaExtras.Menu.BottomPosedLeftAlignedPopup
    }
    Instantiator {
        id: actions
        property var source: null
        property int row: -1
        model: []
        onObjectAdded: (index, object) => context.addMenuItem(object)
        onObjectRemoved: (index, object) => context.removeMenuItem(object)
        delegate: PlasmaExtras.MenuItem {
            required property var modelData
            text: modelData.text ?? ""
            icon: modelData.icon ?? null
            separator: modelData.type === "separator"
            section: modelData.type === "title"
            enabled: modelData.type !== "title" && (modelData.enabled ?? true)
            onClicked: {
                if (modelData.pin === true) {
                    sheet.launcher.rootModel.favoritesModel.addFavorite(modelData.favoriteId);
                } else if (modelData.pin === false) {
                    sheet.launcher.rootModel.favoritesModel.removeFavorite(modelData.favoriteId);
                } else if (actions.source.trigger(actions.row, modelData.actionId, modelData.actionArgument)) {
                    sheet.launcher.expanded = false;
                }
            }
        }
    }

    ColumnLayout {
        id: body
        anchors.fill: parent
        anchors.margins: Zy.grid
        spacing: Zy.group

        // Entrada curta a partir da barra; com animações desligadas a duração é zero.
        transform: Translate { id: slide }
        ParallelAnimation {
            id: entrance
            NumberAnimation { target: slide; property: "y"; from: Zy.group; to: 0; duration: Zy.enter; easing.type: Easing.OutCubic }
            NumberAnimation { target: body; property: "opacity"; from: 0; to: 1; duration: Zy.enter; easing.type: Easing.OutCubic }
        }

        PlasmaExtras.SearchField {
            id: search
            Layout.fillWidth: true
            Layout.preferredHeight: Kirigami.Units.gridUnit * 2.2
            focus: true
            leftPadding: Kirigami.Units.gridUnit * 1.8
            background: Glass { focused: search.activeFocus }
            placeholderText: "Pesquisar aplicativos, arquivos e configurações"
            Accessible.name: placeholderText
            onTextChanged: sheet.launcher.query = text
            Keys.onDownPressed: sheet.enter()
            Keys.onReturnPressed: {
                if (sheet.searching && results.count > 0) {
                    results.currentIndex = Math.max(0, results.currentIndex);
                    results.currentItem.launch();
                }
            }
            Keys.onEnterPressed: event => Keys.returnPressed(event)
        }

        RowLayout {
            Layout.fillWidth: true
            Layout.leftMargin: Zy.grid
            Kirigami.Heading {
                Layout.fillWidth: true
                level: 4
                font.weight: Font.DemiBold
                text: sheet.searching ? "Resultados" : sheet.allApps ? "Todos os aplicativos" : "Fixados"
            }
            PC3.Button {
                visible: !sheet.searching
                text: sheet.allApps ? "Fixados" : "Todos os aplicativos"
                icon.name: sheet.allApps ? "go-previous-symbolic" : "view-list-text-symbolic"
                onClicked: {
                    sheet.allApps = !sheet.allApps;
                    sheet.enter();
                }
            }
        }

        Item {
            Layout.fillWidth: true
            Layout.fillHeight: true

            ColumnLayout {
                anchors.fill: parent
                visible: sheet.page === pinned
                spacing: Zy.group

                PC3.ScrollView {
                    Layout.fillWidth: true
                    Layout.fillHeight: true
                    PC3.ScrollBar.horizontal.policy: PC3.ScrollBar.AlwaysOff
                    GridView {
                        id: pinned
                        clip: true
                        cellWidth: Math.floor(width / sheet.columns)
                        cellHeight: Kirigami.Units.gridUnit * 6.2
                        model: sheet.launcher.rootModel.favoritesModel
                        keyNavigationEnabled: true
                        boundsBehavior: Flickable.StopAtBounds
                        delegate: AppItem {
                            menu: sheet
                            tile: true
                            width: pinned.cellWidth
                        }
                        Keys.onUpPressed: event => {
                            if (currentIndex < sheet.columns) {
                                search.forceActiveFocus();
                            } else {
                                moveCurrentIndexUp();
                            }
                        }
                        PlasmaExtras.PlaceholderMessage {
                            anchors.centerIn: parent
                            visible: pinned.count === 0
                            text: "Nada fixado"
                            explanation: "Clique com o botão direito em um aplicativo e escolha Fixar."
                        }
                    }
                }
                Kirigami.Heading {
                    Layout.leftMargin: Zy.grid
                    visible: recent.count > 0
                    level: 4
                    font.weight: Font.DemiBold
                    text: "Recentes"
                }
                Glass {
                    Layout.fillWidth: true
                    Layout.preferredHeight: recent.implicitHeight + Zy.unit * 2
                    visible: recent.count > 0
                    GridView {
                        id: recent
                        anchors.fill: parent
                        anchors.margins: Zy.unit
                        implicitHeight: cellHeight * Math.min(3, Math.ceil(count / 2))
                        clip: true
                        interactive: false
                        activeFocusOnTab: true
                        keyNavigationEnabled: true
                        cellWidth: Math.floor(width / 2)
                        cellHeight: Kirigami.Units.gridUnit * 2.6
                        model: sheet.launcher.recentModel
                        delegate: AppItem {
                            menu: sheet
                            showDescription: true
                            width: recent.cellWidth
                        }
                    }
                }
            }

            PC3.ScrollView {
                anchors.fill: parent
                visible: sheet.page === list
                PC3.ScrollBar.horizontal.policy: PC3.ScrollBar.AlwaysOff
                ListView {
                    id: list
                    clip: true
                    // A linha 0 são os favoritos; a 1 existe quando os aplicativos terminam de carregar.
                    model: sheet.launcher.rootModel.count > 1 ? sheet.launcher.rootModel.modelForRow(1) : null
                    boundsBehavior: Flickable.StopAtBounds
                    section.property: "group"
                    section.criteria: ViewSection.FirstCharacter
                    section.delegate: PC3.Label {
                        required property string section
                        leftPadding: Zy.group
                        topPadding: Zy.grid
                        text: section.toUpperCase()
                        color: Kirigami.Theme.disabledTextColor
                        font.weight: Font.DemiBold
                    }
                    delegate: AppItem {
                        menu: sheet
                        width: ListView.view.width
                    }
                    Keys.onUpPressed: event => {
                        if (currentIndex <= 0) {
                            search.forceActiveFocus();
                        } else {
                            decrementCurrentIndex();
                        }
                    }
                }
            }

            PC3.ScrollView {
                anchors.fill: parent
                visible: sheet.page === results
                PC3.ScrollBar.horizontal.policy: PC3.ScrollBar.AlwaysOff
                ListView {
                    id: results
                    clip: true
                    model: sheet.searching && sheet.launcher.runnerModel.count > 0 ? sheet.launcher.runnerModel.modelForRow(0) : null
                    boundsBehavior: Flickable.StopAtBounds
                    section.property: "group"
                    section.delegate: PC3.Label {
                        required property string section
                        leftPadding: Zy.group
                        topPadding: Zy.grid
                        text: section
                        color: Kirigami.Theme.disabledTextColor
                        font.weight: Font.DemiBold
                    }
                    delegate: AppItem {
                        menu: sheet
                        showDescription: true
                        width: ListView.view.width
                    }
                    Keys.onUpPressed: event => {
                        if (currentIndex <= 0) {
                            search.forceActiveFocus();
                        } else {
                            decrementCurrentIndex();
                        }
                    }
                    PlasmaExtras.PlaceholderMessage {
                        anchors.centerIn: parent
                        visible: results.count === 0
                        text: "Nenhum resultado"
                        explanation: "Tente outro termo."
                    }
                }
            }
        }

        Kirigami.Separator {
            Layout.fillWidth: true
        }

        RowLayout {
            Layout.fillWidth: true
            spacing: Zy.unit

            KCoreAddons.KUser { id: user }
            Sessions.SessionManagement { id: session }

            PC3.ToolButton {
                Layout.fillWidth: true
                Layout.maximumWidth: implicitWidth
                text: user.fullName || user.loginName
                icon.name: "user-identity"
                icon.source: user.faceIconUrl
                Accessible.name: "Conta de " + text
                onClicked: {
                    KCMUtils.KCMLauncher.openSystemSettings("kcm_users");
                    sheet.launcher.expanded = false;
                }
            }
            Item { Layout.fillWidth: true }
            Signature { Layout.alignment: Qt.AlignVCenter }
            Item { Layout.fillWidth: true }
            Repeater {
                model: [{ label: "Arquivos", icon: "folder-symbolic" }, { label: "Terminal", icon: "utilities-terminal-symbolic" },
                        { label: "Configurações", icon: "configure-symbolic" }]
                PC3.ToolButton {
                    required property var modelData
                    required property int index
                    display: PC3.AbstractButton.IconOnly
                    text: modelData.label
                    icon.name: modelData.icon
                    PC3.ToolTip { text: modelData.label }
                    onClicked: {
                        sheet.launcher.shortcuts.trigger(index, "", null);
                        sheet.launcher.expanded = false;
                    }
                }
            }
            PC3.ToolButton {
                id: power
                display: PC3.AbstractButton.IconOnly
                text: "Energia"
                icon.name: "system-shutdown-symbolic"
                down: pressed || powerMenu.status === PlasmaExtras.Menu.Open
                PC3.ToolTip { text: "Energia" }
                onClicked: powerMenu.openRelative()
            }
            PlasmaExtras.Menu {
                id: powerMenu
                visualParent: power
                placement: PlasmaExtras.Menu.TopPosedLeftAlignedPopup
                PlasmaExtras.MenuItem {
                    text: "Bloquear"
                    icon: "system-lock-screen"
                    visible: session.canLock
                    onClicked: session.lock()
                }
                PlasmaExtras.MenuItem {
                    text: "Suspender"
                    icon: "system-suspend"
                    visible: session.canSuspend
                    onClicked: session.suspend()
                }
                PlasmaExtras.MenuItem {
                    text: "Encerrar sessão"
                    icon: "system-log-out"
                    visible: session.canLogout
                    onClicked: session.requestLogout()
                }
                PlasmaExtras.MenuItem { separator: true }
                PlasmaExtras.MenuItem {
                    text: "Reiniciar"
                    icon: "system-reboot"
                    visible: session.canReboot
                    onClicked: session.requestReboot()
                }
                PlasmaExtras.MenuItem {
                    text: "Desligar"
                    icon: "system-shutdown"
                    visible: session.canShutdown
                    onClicked: session.requestShutdown()
                }
            }
        }
    }
}
