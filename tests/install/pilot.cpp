// Test-only Qt driver. The plugin lives in the extra initrd, never on the ISO.
#include <QApplication>
#include <QMessageBox>
#include <QComboBox>
#include <QLineEdit>
#include <QListView>
#include <QPushButton>
#include <QButtonGroup>
#include <QRadioButton>
#include <QCheckBox>
#include <QLabel>
#include <QFile>
#include <QFileInfo>
#include <QTimer>
#include <QGenericPlugin>
#include <cstdio>
#include <cstdlib>

static QByteArray readFile(const char *path) {
    QFile file(path);
    return file.open(QIODevice::ReadOnly) ? file.readAll().trimmed() : QByteArray();
}
static void mark(const char *s) {
    QFile trace("/dev/ttyS0");
    if (trace.open(QIODevice::WriteOnly))
        trace.write("LAB " + QByteArray(s) + "\n");
}
static void failure(const char *s) {
    mark(("pilot " + QByteArray(s)).constData());
    std::_Exit(2);
}
static void shot(QWidget *w, const char *name) {
    if (!w->grab().save("/opt/zyoslab/" + QString(name) + ".png"))
        failure("ERROR capture");
}
static bool approved() {
    return readFile("/sys/class/dmi/id/product_name") == "ZyOS-Install-QA"
        && readFile("/sys/class/block/vda/serial") == "ZYOSLAB"
        && QFile::exists("/opt/zyoslab/authorized");
}

class Pilot : public QGenericPlugin {
    Q_OBJECT
    Q_PLUGIN_METADATA(IID QGenericPluginFactoryInterface_iid FILE "keys.json")
public:
    QObject *create(const QString &, const QString &) override {
        // Generic Qt plugins are inherited by child GUI processes. Never drive
        // or time out a helper that has no Calamares wizard.
        if (!approved() || QFileInfo("/proc/self/exe").canonicalFilePath() != "/usr/bin/calamares")
            return nullptr;
        static bool attached = false;
        if (attached) return nullptr;
        attached = true;
        qunsetenv("QT_QPA_GENERIC_PLUGINS");
        auto *timer = new QTimer(this);
        timer->setSingleShot(true);
        connect(timer, &QTimer::timeout, this, [this,timer] {
            timer->start(1000); // Also handles the nested event loop of the final prompt.
            advance();
        });
        timer->start(3000);
        mark("driver");
        return timer;
    }
private:
    int step = 0, ticks = 0;
    void advance() {
        static const int scale = readFile("/proc/cmdline").contains("zyoslab_tcg=1") ? 4 : 1;
        if (++ticks > (step >= 8 ? 600 : 100) * scale)
            failure(("ERROR page timeout " + QByteArray::number(step)).constData());
        QWidget *w = nullptr;
        for (auto *window : QApplication::topLevelWidgets())
            if (window->objectName() == "mainApp" && window->isVisible()) w = window;
        if (!w) return;
        if (auto *box = qobject_cast<QMessageBox *>(QApplication::activeModalWidget())) {
            if (step == 8 && box->icon() == QMessageBox::Question &&
                box->windowTitle().contains("Instalação", Qt::CaseInsensitive) && approved()) {
                for (auto *b : box->buttons()) {
                    if (box->buttonRole(b) == QMessageBox::AcceptRole) {
                        mark("commit");
                        ++step;
                        b->click();
                        return;
                    }
                }
            }
            if (box->icon() == QMessageBox::Critical) failure("ERROR Calamares critical dialog");
            return;
        }
        auto *next = w->findChild<QPushButton *>("view-button-next");
        if (!next) return;
        if (step >= 8) {
            QLabel *done = nullptr;
            for (auto *item : w->findChildren<QLabel *>("mainText"))
                if (item->isVisible()) done = item;
            if (!done) return;
            shot(w, "finished");
            if (!done->text().contains("Tudo pronto")) failure("ERROR install failed");
            mark("finished");
            std::_Exit(0); // The mounted targets have already been detached by Calamares.
        }
        if (!next->isEnabled() && step != 3 && step != 5) return;
        switch (step) {
        case 0:
            shot(w, "welcome");
            mark("welcome");
            break;
        case 1:
            mark("locale");
            break;
        case 2: {
            auto *models = w->findChild<QComboBox *>("physicalModelSelector");
            auto *layouts = w->findChild<QListView *>("layoutSelector");
            if (!models || !layouts || !layouts->isVisible()) failure("ERROR keyboard page");
            int model = models->findData("abnt2");
            if (model >= 0) models->setCurrentIndex(model);
            auto *m = layouts->model();
            for (int i = 0; i < m->rowCount(); ++i) {
                auto item = m->index(i, 0);
                if (item.data(Qt::UserRole + 1).toString() == "br")
                    layouts->setCurrentIndex(item);
            }
            if (layouts->currentIndex().data(Qt::UserRole + 1).toString() != "br")
                failure("ERROR layout");
            shot(w, "keyboard");
            mark(model >= 0 ? "ABNT2" : "layout-br-no-separate-abnt2");
            break;
        }
        case 3:
            // Calamares 3.3.14 Config::InstallChoice::Erase = 2.
            for (auto *radio : w->findChildren<QRadioButton *>()) {
                if (radio->isVisible() && radio->isEnabled() && radio->group()
                    && radio->group()->id(radio) == 2 && approved()) {
                    radio->click();
                    mark("erase-new-qcow2");
                    ++step;
                    return;
                }
            }
            return;
        case 4:
            shot(w,"partition");
            break;
        case 5: {
            auto field = [w](const char *name, const QString &value) {
                auto *line = w->findChild<QLineEdit *>(name);
                if (!line || !line->isVisible()) failure("ERROR user field");
                line->setText(value);
                emit line->textEdited(value);
            };
            field("textBoxFullName","ZyOS Lab");
            field("textBoxLoginName","labuser");
            field("textBoxHostname","zyoslab");
            auto password = QString::fromLatin1(readFile("/opt/zyoslab/password"));
            for (auto name : {"textBoxUserPassword","textBoxUserVerifiedPassword"}) field(name,password);
            if (auto *box=w->findChild<QCheckBox *>("checkBoxDoAutoLogin")) box->setChecked(false);
            mark("account");
            ++step;
            return;
        }
        case 6:
            break;
        case 7: {
            auto *page = w->findChild<QWidget *>("summaryStep");
            if (!page || !page->isVisible()) failure("ERROR summary page");
            shot(w, "summary");
            QString text;
            for (auto *label : page->findChildren<QLabel *>()) text += label->text();
            // Only the checksum-pinned Alpha 5 baseline has the known broken
            // substitution. Never apply its expectation to the candidate.
            if (QFile::exists("/opt/zyoslab/alpha5")) {
                if (!text.contains("para 1")) failure("ERROR unexpected baseline summary");
                mark("summary-alpha5");
                break;
            }
            if (!text.contains("fuso horário") || !text.contains("modelo do teclado")
                || !text.contains("Paulo") || text.contains("para 1") || text.contains("%1"))
                failure("ERROR pt_BR summary");
            mark("summary-ok");
            break;
        }
        }
        ticks = 0;
        ++step;
        next->click();
    }
};
#include "pilot.moc"
