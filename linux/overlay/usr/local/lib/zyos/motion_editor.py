"""Coleção e editor local. A seleção só chega ao Plasma ao aceitar o diálogo."""
import json
from pathlib import Path
import re
import shutil
import tempfile

from PySide6.QtCore import QSize, Qt, QTimer, QThread, Signal, QUrl
from PySide6.QtGui import QIcon, QImage, QPainter, QPixmap
from PySide6.QtMultimedia import QMediaPlayer, QVideoSink
from PySide6.QtWidgets import (
    QComboBox, QDialog, QDoubleSpinBox, QFileDialog, QFormLayout,
    QHBoxLayout, QLabel, QLineEdit, QListWidget, QListWidgetItem, QMessageBox,
    QProgressBar, QPushButton, QScrollArea, QSizePolicy, QSlider, QSpinBox,
    QStackedWidget, QVBoxLayout, QWidget,
)

import motion_media as media

ORIGINALS = {
    "horizon": "Black Horizon", "carbon": "Liquid Carbon", "eclipse": "Crimson Eclipse",
    "gold": "Golden Atmosphere", "orbit": "Silent Orbit",
}
ART = Path("/usr/share/zyos/motion")
TOKEN = re.compile(r"[a-f0-9]{32}-(?:v7|[1-9][0-9]{0,2})")
STYLE = """
QDialog, QScrollArea, QScrollArea > QWidget > QWidget { background: #101216; }
QWidget { color: #F5F5F7; font-size: 10pt; }
QLabel { background: transparent; }
QLabel#heading { font-size: 17pt; font-weight: bold; }
QLabel#caption { color: #A1A1AA; }
QLabel#section { color: #FFD400; font-weight: bold; }
QPushButton, QComboBox, QLineEdit, QAbstractSpinBox {
    background: #191C21; border: 1px solid #3A404B; border-radius: 8px;
    padding: 6px 9px; min-height: 16px;
}
QComboBox QAbstractItemView { background: #191C21; selection-background-color: #3A404B; }
QAbstractSpinBox { padding-right: 18px; }
QPushButton:hover, QComboBox:hover, QLineEdit:focus, QAbstractSpinBox:focus { border-color: #FFD400; }
QPushButton#accent { background: #FFD400; border-color: #FFD400; color: #08090B; font-weight: bold; }
QPushButton#accent:hover { background: #FFE36E; }
QPushButton:disabled, QPushButton#accent:disabled { background: #191C21; color: #6B7280; border-color: #252932; }
QPushButton#remove { color: #FF7A84; }
QPushButton#nav:checked { color: #FFD400; background: #252932; border-color: #6B5900; }
QListWidget, QScrollArea { background: transparent; border: none; outline: none; }
QListWidget::item { padding: 6px; border: 1px solid transparent; border-radius: 8px; }
QListWidget::item:selected { background: #252932; border-color: #FFD400; color: #F5F5F7; }
QListWidget::item:hover:!selected { background: #191C21; }
QSlider::groove:horizontal { height: 4px; background: #3A404B; border-radius: 2px; }
QSlider::sub-page:horizontal { background: #FFD400; }
QSlider::handle:horizontal { width: 12px; margin: -4px 0; background: #FFD400; border-radius: 6px; }
QProgressBar { color: #F5F5F7; background: #252932; border: none; }
QProgressBar::chunk { background: #6B5900; }
"""


def label(text="", style=""):
    widget = QLabel(text)
    widget.setTextFormat(Qt.PlainText)
    widget.setObjectName(style)
    return widget


def button(text, action, style=""):
    widget = QPushButton(text)
    widget.setAutoDefault(False)
    widget.setObjectName(style)
    widget.clicked.connect(action)
    return widget


def combo(items):
    widget = QComboBox()
    for name, value in items:
        widget.addItem(name, value)
    widget.setSizeAdjustPolicy(QComboBox.AdjustToMinimumContentsLengthWithIcon)
    return widget


def row(*items):
    layout = QHBoxLayout()
    for item in items:
        if item is None:
            layout.addStretch()
        else:
            layout.addWidget(item)
    return layout


def seconds():
    spin = QDoubleSpinBox()
    spin.setDecimals(2)
    spin.setSuffix(" s")
    spin.setSingleStep(0.5)
    spin.setKeyboardTracking(False)
    return spin


def size_text(n):
    return f"{n / 2**20:.1f} MiB" if n < 2**30 else f"{n / 2**30:.2f} GiB"


def details(data):
    return (f"{data['width']} × {data['height']}   ·   {data['fps']:.2f} fps   ·   "
            f"{data['duration']:.2f} s   ·   {size_text(data['size'])}")


def listing(folder):
    for token, title in ORIGINALS.items():
        yield token, title, ART / (token + ".jpg"), "Animação original   ·   Reprodução silenciosa"
    # Only read metadata from copies previously normalized by the importer.
    clips = [p for p in folder.iterdir() if TOKEN.fullmatch(p.name) and not p.is_symlink() and p.is_dir()]
    for path in sorted(clips, key=lambda p: p.stat().st_mtime_ns, reverse=True):
        try:
            if path.name.endswith("-v7"):
                meta = path / "meta.json"
                poster = path / "poster.jpg"
                if any(p.is_symlink() or not p.is_file() for p in (meta, poster, path / "video.mp4")):
                    continue
                if meta.stat().st_size > 65536:
                    continue
                data = json.loads(meta.read_text(encoding="utf-8"))
                title = str(data.get("title") or "Vídeo importado").strip()[:60]
                yield path.name, title, poster, details(data)
            else:
                poster = path / "001.jpg"
                if not poster.is_symlink() and poster.is_file():
                    yield path.name, "Clipe da Alpha 6", poster, f"{int(path.name.split('-')[-1]) / 30:.2f} s   ·   Sequência JPEG"
        except (OSError, AttributeError, TypeError, KeyError, ValueError):
            continue


class Job(QThread):
    progress = Signal(int)

    def __init__(self, parent, fn):
        super().__init__(parent)
        self.fn = fn
        self.result = None
        self.problem = ""

    def run(self):
        try:
            self.result = self.fn(self)
        except InterruptedError:
            self.problem = "Operação cancelada."
        except ValueError as error:
            self.problem = str(error)
        except Exception:
            self.problem = "Falha ao preparar a mídia. Verifique o arquivo, o espaço livre e o isolamento local."


class Preview(QWidget):
    """One frame on screen. No QMediaPlayer is created for the list."""
    def __init__(self):
        super().__init__()
        self.image = QImage()
        self.setMinimumSize(250, 142)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)

    def display(self, image):
        self.image = image
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.fillRect(self.rect(), Qt.black)
        if not self.image.isNull():
            painter.setRenderHint(QPainter.SmoothPixmapTransform)
            target = self.rect()
            target.setSize(self.image.size().scaled(self.size(), Qt.KeepAspectRatio))
            target.moveCenter(self.rect().center())
            painter.drawImage(target, self.image)
        painter.end()


class Editor(QDialog):
    def __init__(self, folder):
        super().__init__()
        self.folder = Path(folder)
        self.token = ""
        self.source = self.selected = self.info = self.job = self.player = None
        self.pending = self.staging = self.video = None
        self.closing = False
        self.setWindowTitle("ZyOS Motion")
        self.setStyleSheet(STYLE)
        screen = self.screen().availableGeometry()
        self.resize(min(1020, screen.width()-36), min(666, screen.height()-60))
        main = QVBoxLayout(self)
        main.setContentsMargins(20, 18, 20, 18)
        main.setSpacing(15)
        self.collection = button("Coleção", lambda: self.change_tab(0), "nav")
        self.edit = button("Trecho", lambda: self.change_tab(1), "nav")
        self.collection.setCheckable(True)
        self.edit.setCheckable(True)
        self.edit.setEnabled(False)
        self.choose = button("Importar vídeo…", self.browse, "accent")
        main.addLayout(row(label("ZyOS Motion", "heading"), None, self.collection, self.edit, self.choose))

        content = QHBoxLayout()
        content.setSpacing(20)
        main.addLayout(content, 1)
        self.tabs = QStackedWidget()
        self.tabs.setFixedWidth(300)
        content.addWidget(self.tabs)
        self.make_collection()
        self.make_controls()
        right = QVBoxLayout()
        right.setSpacing(10)
        content.addLayout(right, 1)
        self.category = label("", "section")
        self.title = label("", "heading")
        self.title.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Preferred)
        self.description = label("", "caption")
        self.description.setWordWrap(True)
        self.preview = Preview()
        for w in (self.category, self.title, self.description, self.preview):
            right.addWidget(w)
        self.back = button("− 1 s", lambda: self.jump(-1000))
        self.forward = button("+ 1 s", lambda: self.jump(1000))
        self.play = button("Reproduzir", self.toggle)
        self.time = label("0,00 s")
        self.seek = QSlider(Qt.Horizontal)
        self.seek.setAccessibleName("Posição da prévia")
        self.seek.valueChanged.connect(self.seek_to)
        self.seek.setEnabled(False)
        self.timeline = QWidget()
        layout = row(self.play, self.back, self.seek, self.forward, self.time)
        layout.setContentsMargins(0, 0, 0, 0)
        self.timeline.setLayout(layout)
        right.addWidget(self.timeline)
        self.delay = QTimer(self)
        self.delay.setSingleShot(True)
        self.delay.timeout.connect(self.fetch_frame)
        self.estimate = label("", "caption")
        self.estimate.setWordWrap(True)
        self.prepare_btn = button("Preparar prévia", self.prepare)
        self.fav = button("Favoritar", self.favorite)
        self.delete = button("Excluir cópia", self.delete_copy, "remove")
        right.addLayout(row(self.estimate, None, self.fav, self.delete, self.prepare_btn))
        self.notice = label("", "caption")
        self.notice.setWordWrap(True)
        self.progress = QProgressBar()
        self.progress.hide()
        self.abort = button("Interromper", self.interrupt)
        self.abort.hide()
        main.addLayout(row(self.notice, self.progress, self.abort))
        self.apply = button("Usar seleção", self.accept_selection, "accent")
        self.reset = button("Restaurar padrão", self.restore_default)
        self.cancel = button("Cancelar", self.reject)
        main.addLayout(row(self.reset, None, self.cancel, self.apply))
        self.refresh()
        self.change_tab(0)

    def make_collection(self):
        left = QWidget()
        panel = QVBoxLayout(left)
        panel.setContentsMargins(0, 0, 0, 0)
        self.search = QLineEdit()
        self.search.setPlaceholderText("Pesquisar na coleção")
        self.search.setClearButtonEnabled(True)
        self.search.textChanged.connect(self.filter)
        self.category_box = combo([("Toda a coleção", 0), ("CEZBYTE Originals", 1),
                                   ("Meus vídeos · recentes primeiro", 2), ("Favoritos", 3)])
        self.category_box.currentIndexChanged.connect(self.filter)
        self.items = QListWidget()
        self.items.setIconSize(QSize(92, 52))
        self.items.setSpacing(2)
        self.items.currentItemChanged.connect(self.show_selection)
        for widget in (self.search, self.category_box, self.items):
            panel.addWidget(widget)
        self.tabs.addWidget(left)

    def make_controls(self):
        controls = QWidget()
        form = QFormLayout(controls)
        form.setContentsMargins(0, 0, 14, 0)
        form.setVerticalSpacing(8)
        form.setFieldGrowthPolicy(QFormLayout.AllNonFixedFieldsGrow)
        self.start, self.end, self.poster = seconds(), seconds(), seconds()
        self.preset = combo([("Vídeo completo", None), ("Personalizado", 0)] +
                            [(f"{n} segundos" if n < 60 else f"{n//60} min", n)
                             for n in (5, 10, 15, 30, 60, 120, 300)])
        self.preset.activated.connect(self.duration)
        self.profile = combo([("Automático", "auto"), ("Econômico", "economy"),
                              ("Equilibrado", "balanced"), ("Qualidade", "quality")])
        self.resolution = combo([("Automática", "auto"), ("Original", "original")] +
                                [(f"{n}p", n) for n in (480, 720, 1080, 1440, 2160)])
        self.fps = combo([("Automática", "auto"), ("Original", "original")] +
                         [(f"{n} fps", n) for n in (15, 24, 30, 60)])
        self.limit = QSpinBox()
        self.limit.setRange(0, 1048576)
        self.limit.setSuffix(" MiB")
        self.limit.setSpecialValueText("Automático")
        self.limit.setKeyboardTracking(False)
        form.addRow(label("INTERVALO", "section"))
        for caption, field in (("Duração", self.preset), ("Início", self.start), ("Fim", self.end),
                               ("Quadro fixo", self.poster)):
            form.addRow(caption, field)
        form.addRow(button("Fixar quadro da posição atual", self.pick_frame))
        form.addRow(label("CONVERSÃO LOCAL", "section"))
        for caption, field in (("Perfil", self.profile), ("Resolução", self.resolution),
                               ("Quadros", self.fps), ("Teto da cópia", self.limit)):
            form.addRow(caption, field)
        for spin in (self.start, self.end, self.poster, self.limit):
            spin.valueChanged.connect(self.changed)
        for box in (self.profile, self.resolution, self.fps):
            box.currentIndexChanged.connect(self.changed)
        area = QScrollArea()
        area.setWidgetResizable(True)
        area.setWidget(controls)
        self.tabs.addWidget(area)

    def refresh(self):
        self.items.blockSignals(True)
        self.items.clear()
        for entry in listing(self.folder):
            token, title, poster, _ = entry
            icon = QIcon(QPixmap(str(poster)).scaled(184, 104, Qt.KeepAspectRatio, Qt.SmoothTransformation))
            item = QListWidgetItem(icon, title)
            item.setToolTip(title)
            item.setData(Qt.UserRole, entry)
            self.items.addItem(item)
        self.items.blockSignals(False)
        self.filter()

    def filter(self):
        first = None
        for i in range(self.items.count()):
            item = self.items.item(i)
            token = item.data(Qt.UserRole)[0]
            show = (True, token in ORIGINALS, token not in ORIGINALS,
                    (self.folder / (token + ".favorite")).is_file())[self.category_box.currentIndex()]
            show = show and self.search.text().casefold() in item.text().casefold()
            item.setHidden(not show)
            if first is None and show:
                first = item
        self.items.blockSignals(True)
        self.items.setCurrentItem(first)
        self.items.blockSignals(False)
        self.show_selection(first)

    def favorite(self):
        path = self.folder / (self.selected + ".favorite")
        try:
            if path.exists():
                path.unlink()
            else:
                with path.open("xb"):
                    pass
        except OSError:
            self.notice.setText("Não foi possível alterar os favoritos.")
            return
        if self.category_box.currentIndex() == 3:
            self.filter()
        else:
            self.fav.setText("Desfavoritar" if path.exists() else "Favoritar")

    def delete_copy(self):
        if not self.selected or not TOKEN.fullmatch(self.selected):
            return
        prompt = ("Excluir agora a cópia preparada? O original será mantido. "
                  "Se ela estiver em uso, o fundo estático será exibido.")
        if QMessageBox.question(self, "Excluir cópia", prompt) != QMessageBox.Yes:
            return
        self.release_player()
        try:
            shutil.rmtree(self.folder / self.selected)
            (self.folder / (self.selected + ".favorite")).unlink(missing_ok=True)
        except OSError:
            self.notice.setText("Não foi possível remover a cópia.")
        self.refresh()

    def change_tab(self, tab):
        self.delay.stop()
        self.collection.setChecked(tab == 0)
        self.edit.setChecked(tab == 1)
        self.tabs.setCurrentIndex(tab)
        self.prepare_btn.setVisible(tab == 1)
        self.estimate.setVisible(tab == 1)
        self.fav.setVisible(tab == 0)
        self.delete.setVisible(tab == 0)
        if tab == 0:
            self.show_selection(self.items.currentItem())
        elif self.pending:
            self.prepared(self.pending)
        else:
            self.show_source()

    def show_selection(self, current):
        if self.tabs.currentIndex() != 0:
            return
        self.release_player()
        self.selected = None
        self.apply.setEnabled(bool(current))
        self.fav.setEnabled(bool(current))
        self.delete.setVisible(False)
        self.notice.setText("Confirme o destino e o modo de reprodução nas Configurações.")
        if not current:
            self.category.clear()
            self.title.setText("Nenhum resultado")
            self.description.setText("Tente outro filtro ou importe um vídeo local.")
            self.preview.display(QImage())
            return
        token, title, poster, info = current.data(Qt.UserRole)
        self.selected = token
        self.category.setText("CEZBYTE ORIGINALS" if token in ORIGINALS else "MEUS VÍDEOS")
        self.title.setText(title)
        self.description.setText(info)
        self.preview.display(QImage(str(poster)))
        self.delete.setVisible(token not in ORIGINALS)
        self.fav.setText("Desfavoritar" if (self.folder / (token + ".favorite")).is_file() else "Favoritar")
        video = ART / (token + ".mp4") if token in ORIGINALS else poster.parent / "video.mp4"
        if (token in ORIGINALS or token.endswith("-v7")) and video.is_file() and not video.is_symlink():
            # Looking through the collection never starts a decoder.
            self.video = video
            self.timeline.show()
            self.play.setEnabled(True)
            self.play.setText("Reproduzir")
            self.update_length(0)
            self.update_position(0)

    def release_player(self):
        self.video = None
        if self.player:
            self.player.stop()
            self.player.setVideoSink(None)
            self.player.setSource(QUrl())
            self.player.deleteLater()
            self.player = None
        self.timeline.hide()

    def start_player(self, path):
        # Never open a user-supplied path here. Only read silent normalized
        # copies or the public assets distributed with the operating system.
        self.release_player()
        player = QMediaPlayer(self)
        self.player = player
        sink = QVideoSink(player)
        player.setVideoSink(sink)
        sink.videoFrameChanged.connect(self.display_frame)
        player.durationChanged.connect(self.update_length)
        player.positionChanged.connect(self.update_position)
        player.playbackStateChanged.connect(self.update_play)
        player.errorOccurred.connect(self.failed_playback)
        player.setLoops(QMediaPlayer.Infinite)
        self.timeline.show()
        self.play.setEnabled(True)
        self.play.setText("Reproduzir")
        self.update_length(0)
        self.update_position(0)
        player.setSource(QUrl.fromLocalFile(str(path)))

    def display_frame(self, frame):
        if self.player and self.sender() == self.player.videoSink() and frame.isValid():
            self.preview.display(frame.toImage())

    def failed_playback(self):
        if self.sender() == self.player:
            self.notice.setText("Não foi possível reproduzir a prévia. Verifique o suporte de vídeo do Qt.")

    def update_play(self):
        if self.player:
            self.play.setText("Pausar" if self.player.isPlaying() else "Reproduzir")

    def update_length(self, duration):
        self.seek.setEnabled(duration > 0)
        self.seek.setRange(0, duration)

    def update_position(self, pos):
        self.seek.blockSignals(True)
        self.seek.setValue(pos)
        self.seek.blockSignals(False)
        self.time.setText(f"{pos / 1000:.2f} s")

    def toggle(self):
        if self.video and not self.player:
            self.start_player(self.video)
        if self.player:
            self.player.pause() if self.player.isPlaying() else self.player.play()

    def jump(self, delta):
        self.seek.setValue(self.seek.value() + delta)

    def seek_to(self, pos):
        self.time.setText(f"{pos / 1000:.2f} s")
        if self.player:
            self.player.setPosition(pos)
        elif self.source and self.tabs.currentIndex() == 1:
            self.delay.start(200)

    def browse(self):
        path, _ = QFileDialog.getOpenFileName(self, "Escolher vídeo local", "",
            "Vídeos e animações (*.mp4 *.mkv *.webm *.mov *.gif *.apng *.MP4 *.MKV *.WEBM *.MOV *.GIF *.APNG)")
        if path:
            self.open_source(Path(path))

    def open_source(self, path):
        if self.job:
            if self.operation == "frame":
                self.delay.stop()
                self.after_frame = lambda: self.open_source(path)
                self.interrupt()
            return
        self.release_player()
        self.delay.stop()
        self._opening = path
        self.launch("probe", lambda job: media.probe(path, job.isInterruptionRequested))

    def opened(self, data):
        self.discard()
        self.source, self.info = self._opening, data
        self.edit.setEnabled(True)
        self.preset.setCurrentIndex(0)
        for spin in (self.start, self.end, self.poster):
            spin.blockSignals(True)
            spin.setMaximum(data["duration"])
            spin.setValue(spin.maximum() if spin == self.end else 0)
            spin.blockSignals(False)
        self.change_tab(1)

    def show_source(self):
        self.release_player()
        self.category.setText("TRECHO LOCAL")
        self.title.setText(self.source.stem)
        self.description.setText(details(self.info))
        self.preview.display(QImage())
        self.timeline.show()
        self.play.setEnabled(False)
        self.play.setText("Original")
        last = self.info["duration"] - 1 / self.info["fps"]
        self.update_length(min(2147483647, max(1, int(last * 1000))))
        self.update_position(round(self.poster.value() * 1000))
        self.changed()
        self.delay.start(50)

    def fetch_frame(self):
        if self.closing:
            return
        if self.job:
            self.delay.start(100)
        elif self.source and not self.player and self.tabs.currentIndex() == 1:
            self.requested = self.seek.value()
            source, seconds_at = self.source, self.requested / 1000
            self.launch("frame", lambda job: media.preview(source, seconds_at, job.isInterruptionRequested))

    def duration(self):
        length = self.preset.currentData()
        if length == 0:
            return
        if length is None:
            self.start.setValue(0)
        self.end.setValue(self.start.value() + length if length else self.end.maximum())
        self.preset.setCurrentIndex(self.preset.findData(length) if length else 0)

    def pick_frame(self):
        at = self.seek.value()/1000
        if self.player:
            at += self.start.value()
        self.poster.setValue(at)

    def options(self):
        end = self.end.value() if self.end.value() < self.end.maximum() else self.info["duration"]
        options = dict(title=self.source.stem[:60], screen_height=round(self.screen().size().height()
                       * self.screen().devicePixelRatio()), start=self.start.value(), end=end,
                       poster=self.poster.value(), profile=self.profile.currentData(),
                       resolution=self.resolution.currentData(), fps=self.fps.currentData())
        if self.limit.value():
            options["max_mib"] = self.limit.value()
        return options

    def changed(self):
        if not self.info:
            return
        if self.sender() in (self.start, self.end):
            self.preset.setCurrentIndex(1)
            if not self.start.value() <= self.poster.value() < self.end.value():
                self.poster.setValue(self.start.value())
        if self.pending:
            self.discard()
            self.show_source()
        if self.sender() in (self.start, self.poster):
            self.seek.setValue(round(self.sender().value()*1000))
        self.notice.setText("O perfil limita a resolução e os quadros. Prepare a prévia antes de usar.")
        self.prepare_btn.setEnabled(False)
        self.apply.setEnabled(False)
        try:
            opts = self.options()
            if not opts["start"] <= opts["poster"] < opts["end"]:
                raise ValueError("Escolha o quadro fixo dentro do trecho e antes do fim.")
            estimate = media.estimate(self.info, opts)
        except (OSError, ValueError) as error:
            self.notice.setText(str(error))
            self.estimate.clear()
            return
        self.estimate.setText("Estimativa · " + size_text(estimate))
        self.prepare_btn.setEnabled(True)

    def prepare(self):
        if not self.info or self.tabs.currentIndex() != 1 or not self.prepare_btn.isEnabled():
            return
        if self.job:
            if self.operation == "frame":
                self.after_frame = self.prepare
            return
        self.delay.stop()
        self.discard()
        try:
            self.staging = tempfile.TemporaryDirectory(dir=self.folder)
        except OSError:
            self.notice.setText("Não foi possível criar a prévia local.")
            return
        source, dest, opts = self.source, Path(self.staging.name), self.options()
        self.launch("convert", lambda job: media.prepare(source, dest, opts, job.progress.emit,
                                                        job.isInterruptionRequested))

    def prepared(self, token):
        self.pending = token
        path = Path(self.staging.name) / token
        self.category.setText("PRÉVIA EM LOOP")
        self.title.setText(self.source.stem)
        try:
            self.description.setText(details(json.loads((path / "meta.json").read_text(encoding="utf-8"))))
        except (OSError, ValueError, TypeError, KeyError):
            self.discard()
            self.show_source()
            self.notice.setText("A cópia temporária ficou indisponível. Prepare novamente.")
            return
        self.estimate.setText("Cópia silenciosa · H.264")
        self.preview.display(QImage(str(path / "poster.jpg")))
        self.start_player(path / "video.mp4")
        self.player.play()
        self.apply.setEnabled(True)
        self.prepare_btn.setEnabled(False)
        self.notice.setText("Use a seleção para salvar a cópia e voltar às Configurações.")

    def discard(self):
        self.release_player()
        if self.staging:
            self.staging.cleanup()
        self.pending = self.staging = None

    def launch(self, operation, fn):
        self.operation = operation
        self.after_frame = None
        self.job = Job(self, fn)
        self.job.finished.connect(self.completed)
        if operation != "frame":
            self.busy(True)
            self.progress.setRange(0, 100 if operation == "convert" else 0)
            self.progress.setValue(0)
            self.job.progress.connect(self.progress.setValue)
            self.notice.setText("Preparando cópia…" if operation == "convert" else "Lendo dados da mídia…")
        self.job.start()

    def busy(self, active):
        self.progress.setVisible(active)
        self.abort.setVisible(active)
        for control in (self.collection, self.tabs, self.choose, self.prepare_btn, self.reset,
                        self.delete, self.fav, self.apply, self.timeline):
            control.setEnabled(not active)
        self.edit.setEnabled(bool(self.source) and not active)

    def interrupt(self):
        if self.job:
            self.job.requestInterruption()

    def completed(self):
        job, self.job = self.job, None
        job.deleteLater()
        if self.closing:
            self.finish()
            return
        if self.operation == "frame":
            if not self.player and self.tabs.currentIndex() == 1 and self.seek.value() == self.requested:
                if job.problem:
                    self.notice.setText(job.problem)
                elif job.result:
                    self.preview.display(QImage.fromData(job.result, "JPEG"))
            if self.after_frame:
                self.after_frame()
            return
        self.busy(False)
        if job.problem:
            if self.operation == "convert":
                self.discard()
            self.change_tab(self.tabs.currentIndex())
            self.notice.setText(job.problem)
        elif self.operation == "probe":
            self.opened(job.result)
        else:
            self.prepared(job.result)

    def restore_default(self):
        self.token = "default"
        self.finish()

    def accept_selection(self):
        if self.tabs.currentIndex() == 1:
            if not self.pending:
                return
            self.release_player()
            try:
                (Path(self.staging.name) / self.pending).rename(self.folder / self.pending)
            except OSError:
                self.notice.setText("Não foi possível salvar a cópia preparada.")
                return
            self.token = self.pending
        elif self.selected:
            self.token = self.selected
        else:
            return
        self.finish()

    def finish(self):
        self.delay.stop()
        if self.job:
            self.closing = True
            self.interrupt()
            return
        self.discard()
        self.done(int(bool(self.token)))

    def reject(self):
        self.token = ""
        self.finish()


def run(folder):
    dialog = Editor(folder)
    dialog.exec()
    return dialog.token
