// SPDX-License-Identifier: GPL-3.0-or-later
// Estilo ZyOS: o Breeze sem alterações, com vidro no fundo das janelas do sistema.
//
// O vidro só existe quando o esquema de cores pede (transparência em
// Colors:Header) e o KWin está desfocando. Sem uma das duas coisas a janela é
// pintada opaca. É desfoque com tinta; não há refração.
#include <KColorScheme>
#include <KWindowEffects>
#include <QApplication>
#include <QEvent>
#include <QPaintEvent>
#include <QPainter>
#include <QProxyStyle>
#include <QStyleFactory>
#include <QStylePlugin>
#include <QSurfaceFormat>
#include <QTimer>
#include <QWidget>
#include <QWindow>

using namespace Qt::StringLiterals;

namespace
{
// Só aplicativos do sistema em que o resultado foi conferido.
bool glassApplication()
{
    static const QStringList names{u"dolphin"_s, u"zyos-desktop"_s, u"center.py"_s};
    const QStringList arguments = QCoreApplication::arguments();
    const QString program = arguments.isEmpty() ? QString() : arguments.first().section(u'/', -1);
    return names.contains(program);
}

class Style : public QProxyStyle
{
    Q_OBJECT
public:
    Style()
        : QProxyStyle(QStyleFactory::create(u"breeze"_s))
        , m_glass(glassApplication())
    {
        if (m_glass) {
            // Vale para janelas criadas antes de o estilo alcançá-las.
            QSurfaceFormat format = QSurfaceFormat::defaultFormat();
            format.setAlphaBufferSize(8);
            QSurfaceFormat::setDefaultFormat(format);
        }
    }

    using QProxyStyle::polish;
    using QProxyStyle::unpolish;

    void polish(QWidget *widget) override
    {
        const bool window = widget->isWindow() && (widget->windowType() == Qt::Window || widget->windowType() == Qt::Dialog);
        if (m_glass && window && !widget->testAttribute(Qt::WA_TranslucentBackground)) {
            widget->setAttribute(Qt::WA_TranslucentBackground);
            widget->setProperty("_zyos_glass", true);
            // Instalado antes do Breeze, então pinta depois do cabeçalho dele:
            // título, ferramentas e lateral ficam em uma única folha de vidro.
            widget->installEventFilter(this);
        }
        QProxyStyle::polish(widget);
    }

    void unpolish(QWidget *widget) override
    {
        if (widget->property("_zyos_glass").toBool()) {
            widget->removeEventFilter(this);
            widget->setProperty("_zyos_glass", QVariant());
            widget->setAttribute(Qt::WA_TranslucentBackground, false);
            widget->setAttribute(Qt::WA_NoSystemBackground, false);
            if (QWindow *window = widget->windowHandle()) {
                KWindowEffects::enableBlurBehind(window, false);
                KWindowEffects::enableBackgroundContrast(window, false);
            }
        }
        QProxyStyle::unpolish(widget);
    }

    bool eventFilter(QObject *object, QEvent *event) override
    {
        auto widget = qobject_cast<QWidget *>(object);
        if (widget && widget->isWindow() && widget->property("_zyos_glass").toBool()) {
            switch (event->type()) {
            case QEvent::Show:
                // No Wayland, o KWin só informa os efeitos algum tempo depois da
                // primeira janela; sem repetir a consulta ela ficaria opaca.
                for (int delay : {100, 500, 2000}) {
                    QTimer::singleShot(delay, widget, [this, widget] {
                        update(widget);
                    });
                }
                update(widget);
                break;
            case QEvent::WindowActivate:
            case QEvent::WindowDeactivate:
            case QEvent::PaletteChange:
                update(widget);
                widget->update();
                break;
            case QEvent::Paint: {
                QColor color = sheet(widget->isActiveWindow());
                if (!m_blurred) {
                    color.setAlpha(255);
                }
                QPainter painter(widget);
                painter.setCompositionMode(QPainter::CompositionMode_Source);
                painter.setClipRegion(static_cast<QPaintEvent *>(event)->region());
                painter.fillRect(widget->rect(), color);
                break;
            }
            default:
                break;
            }
        }
        return QProxyStyle::eventFilter(object, event);
    }

private:
    // A mesma cor que a decoração usa na barra de título.
    static QColor sheet(bool active)
    {
        return KColorScheme(active ? QPalette::Active : QPalette::Inactive, KColorScheme::Header).background().color();
    }

    void update(QWidget *widget)
    {
        QWindow *window = widget->windowHandle();
        if (!window) {
            return;
        }
        // O contraste escurece o que está atrás; sem ele o texto secundário perderia leitura.
        const bool blurred = sheet(true).alpha() < 255 && KWindowEffects::isEffectAvailable(KWindowEffects::BlurBehind)
            && KWindowEffects::isEffectAvailable(KWindowEffects::BackgroundContrast);
        KWindowEffects::enableBlurBehind(window, blurred);
        KWindowEffects::enableBackgroundContrast(window, blurred, ZYOS_CONTRAST, ZYOS_INTENSITY, ZYOS_SATURATION);
        if (blurred != m_blurred) {
            m_blurred = blurred;
            const auto windows = QApplication::topLevelWidgets();
            for (QWidget *other : windows) {
                other->update();
            }
        }
    }

    const bool m_glass;
    bool m_blurred = false;
};

class Plugin : public QStylePlugin
{
    Q_OBJECT
    Q_PLUGIN_METADATA(IID QStyleFactoryInterface_iid FILE "zyos-glass.json")
public:
    QStyle *create(const QString &key) override
    {
        return key.compare(u"ZyOS"_s, Qt::CaseInsensitive) == 0 ? new Style : nullptr;
    }
};
}

#include "zyos-glass.moc"
