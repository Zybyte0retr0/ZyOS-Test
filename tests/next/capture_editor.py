"""Capture the real editor offscreen with a bundled, public CEZBYTE animation."""
import os
from pathlib import Path
import shutil
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parents[2]
USR = ROOT / "linux/overlay/usr"
sys.path.insert(0, str(USR / "local/lib/zyos"))
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
from PySide6.QtWidgets import QApplication
import motion_editor as editor

editor.ART = USR / "share/zyos/motion"


def wait(app, condition, limit=25):
    deadline = time.monotonic() + limit
    while not condition():
        app.processEvents()
        if time.monotonic() >= deadline:
            raise TimeoutError("O editor não concluiu a operação")
        time.sleep(.015)
    app.processEvents()


def capture(dest):
    app = QApplication.instance() or QApplication([])
    dest.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        source = folder / "Silent Orbit.mp4"
        shutil.copyfile(editor.ART / "orbit.mp4", source)
        ui = editor.Editor(folder)
        ui.resize(1020, 700)
        ui.show()

        def screenshot(name):
            app.processEvents()
            assert ui.grab().save(str(dest / f"motion-{name}.png"))

        def ready():
            return ui.job is None and not ui.delay.isActive()

        try:
            screenshot("collection")
            ui.open_source(source)
            wait(app, ready)
            assert ui.source and not ui.preview.image.isNull(), ui.notice.text()
            screenshot("import")
            ui.start.setValue(1)
            ui.end.setValue(6.5)
            ui.poster.setValue(3.25)
            ui.profile.setCurrentIndex(2)
            ui.resolution.setCurrentIndex(3)
            ui.fps.setCurrentIndex(3)
            wait(app, ready)
            screenshot("trim")
            ui.prepare_btn.click()
            wait(app, ready)
            assert ui.pending, ui.notice.text()
            wait(app, lambda: ui.player.position() > 100)
            ui.play.click()
            screenshot("preview")
            ui.apply.click()
            assert ui.token and (folder / ui.token / "video.mp4").is_file()
        finally:
            ui.reject()
            wait(app, lambda: ui.job is None)


if __name__ == "__main__":
    capture(Path(sys.argv[1]) if len(sys.argv) == 2 else ROOT / "docs/galeria/1.0.0/alpha7")
