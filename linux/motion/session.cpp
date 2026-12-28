// A listener in the wallpaper, never a service or an authority on authentication.
#include <QtQml/QQmlExtensionPlugin>
#include <QtQml/qqml.h>
#include <QtDBus/QDBusConnection>
#include <QtDBus/QDBusPendingCallWatcher>
#include <QtDBus/QDBusPendingReply>
#include <QtCore/QFile>
#include <QtCore/QTimer>

class Session : public QObject {
    Q_OBJECT
    Q_PROPERTY(bool locked READ locked NOTIFY changed)
    Q_PROPERTY(bool busy READ busy NOTIFY changed)
    bool active = true, pressure = false, received = false;
    QTimer poll;

    void checkPressure() {
        QFile psi("/proc/pressure/memory");
        if (!psi.open(QIODevice::ReadOnly)) return;
        const auto sample = psi.readLine().simplified().split(' ').value(1);
        if (!sample.startsWith("avg10=")) return;
        const bool next = sample.mid(6).toDouble() >= (pressure ? 1.0 : 5.0);
        if (pressure != next) { pressure = next; emit changed(); }
    }
public:
    Session() {
        auto bus = QDBusConnection::sessionBus();
        const QString service = QStringLiteral("org.freedesktop.ScreenSaver");
        bus.connect(service, QString(), service, "ActiveChanged", this, SLOT(updateLock(bool)));
        auto call = QDBusMessage::createMethodCall(service, "/ScreenSaver", service, "GetActive");
        auto watcher = new QDBusPendingCallWatcher(bus.asyncCall(call, 1500), this);
        connect(watcher, &QDBusPendingCallWatcher::finished, this, [this](auto *done) {
            QDBusPendingReply<bool> reply = *done;
            if (!received && reply.isValid()) updateLock(reply.value());
            done->deleteLater();
        });
        connect(&poll, &QTimer::timeout, this, &Session::checkPressure);
        poll.setTimerType(Qt::VeryCoarseTimer);
        poll.start(5000);
        checkPressure();
    }
    bool locked() const { return active; }
    bool busy() const { return pressure; }
public slots:
    void updateLock(bool value) {
        received = true;
        if (value == active) return;
        active = value;
        emit changed();
        if (!value) emit resumed();
    }
signals:
    void changed();
    void resumed();
};

#include <QtQuick/QQuickPaintedItem>
#include <QtMultimedia/QVideoSink>
#include <QtMultimedia/QVideoFrame>
#include <QtGui/QPainter>
#include <atomic>
#include <QtCore/QElapsedTimer>

// VideoOutput requires a hardware scene graph. In Qt Quick's software backend,
// present the latest frame only. Replacing the image leaves no history queue.
class RasterVideo : public QQuickPaintedItem {
    Q_OBJECT
    Q_PROPERTY(QVideoSink *sink READ sink CONSTANT)
    Q_PROPERTY(bool cover MEMBER cover)
    Q_PROPERTY(int delivered READ delivered)
    Q_PROPERTY(int converted READ converted)
    std::atomic_bool pending{false};
    std::atomic_int deliveredFrames{0};
    int convertedFrames = 0;
    QElapsedTimer lastConversion;
    QVideoSink output;
    QImage image;
    bool cover = true;
public:
    RasterVideo() {
        // Never queue an unbounded series of full frames to the GUI thread.
        // The decoder may emit much faster than CPU conversion can paint.
        connect(&output, &QVideoSink::videoFrameChanged, this, [this]() {
            ++deliveredFrames;
            if (pending.exchange(true)) return;
            QMetaObject::invokeMethod(this, [this]() {
                pending.store(false);
                const auto frame = output.videoFrame();
                if (!frame.isValid()) return;
                // Bound CPU conversions on high-resolution sources when
                // Qt Quick has no accelerated backend. Audio is never played.
                const int minInterval = frame.height() > 1440 ? 60 : frame.height() > 1080 ? 30 : 0;
                if (lastConversion.isValid() && lastConversion.elapsed() < minInterval) return;
                lastConversion.start();
                image = frame.toImage();
                ++convertedFrames;
                update();
            }, Qt::QueuedConnection);
        }, Qt::DirectConnection);
    }
    int delivered() const { return deliveredFrames.load(); }
    int converted() const { return convertedFrames; }
    QVideoSink *sink() { return &output; }
    // QML needs only readiness. Never box a full QVideoFrame in its JS heap.
    Q_INVOKABLE bool hasFrame(QVideoSink *source) const {
        return source && source->videoFrame().isValid();
    }
    void paint(QPainter *painter) override {
        if (image.isNull()) return;
        const QSizeF scaled = image.size().scaled(boundingRect().size().toSize(),
            cover ? Qt::KeepAspectRatioByExpanding : Qt::KeepAspectRatio);
        painter->setClipRect(boundingRect());
        painter->drawImage(QRectF(boundingRect().center() - QPointF(scaled.width()/2, scaled.height()/2), scaled), image);
    }
};

class MotionPlugin final : public QQmlExtensionPlugin {
    Q_OBJECT
    Q_PLUGIN_METADATA(IID QQmlExtensionInterface_iid)
public:
    void registerTypes(const char *uri) override { qmlRegisterType<Session>(uri, 1, 0, "Session"); qmlRegisterType<RasterVideo>(uri, 1, 0, "RasterVideo"); }
};
#include "session.moc"
