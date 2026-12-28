import QtQuick
import org.cezbyte.motion 1.0
import org.kde.taskmanager as Tasks

Item {
    id: desktop
    readonly property bool paused: session.locked || session.busy || fullScreen.count > 0
    property bool landing: false
    Session {
        id: session
        onResumed: { desktop.landing = true; stopLanding.restart() }
    }
    Timer { id: stopLanding; interval: 1900; onTriggered: desktop.landing = false }
    Tasks.TasksModel {
        id: tasks
        filterByVirtualDesktop: true
        virtualDesktop: desktops.currentDesktop
        filterByActivity: true
        activity: activities.currentActivity
    }
    Tasks.VirtualDesktopInfo { id: desktops }
    Tasks.ActivityInfo { id: activities }
    // Instantiator delegates have no visual or input surface.
    Instantiator {
        id: windows
        model: tasks
        delegate: QtObject {
            required property var model
            property bool covering: model.IsFullScreen && !model.IsMinimized
            onCoveringChanged: fullScreen.count += covering ? 1 : -1
            Component.onDestruction: if (covering) fullScreen.count--
        }
    }
    QtObject { id: fullScreen; property int count: 0 }
}
