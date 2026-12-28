"""Test the real PySide6 dialog, with a disposable collection and public artwork."""
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from unittest.mock import patch

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
ROOT = Path(__file__).resolve().parents[2]
USR = ROOT / "linux/overlay/usr"
sys.path.insert(0, str(USR / "local/lib/zyos"))
try:
    from PySide6.QtWidgets import QApplication
except ImportError:
    QApplication = None


@unittest.skipUnless(QApplication, "Requer PySide6")
class EditorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import motion_editor
        cls.editor = motion_editor
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        artwork = patch.object(self.editor, "ART", USR / "share/zyos/motion")
        artwork.start()
        self.addCleanup(artwork.stop)
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        self.ui = self.editor.Editor(self.folder)
        self.ui.show()
        self.app.processEvents()

    def wait(self, predicate=None):
        end = time.monotonic() + 20
        if predicate is None:
            predicate = lambda: self.ui.job is None and not self.ui.delay.isActive()
        while not predicate():
            self.app.processEvents()
            self.assertLess(time.monotonic(), end, "Tempo esgotado")
            time.sleep(.015)
        self.app.processEvents()

    def tearDown(self):
        self.ui.reject()
        self.wait()
        self.ui.deleteLater()
        self.app.processEvents()

    def test_collection(self):
        ui = self.ui
        self.assertEqual(ui.items.count(), 5)
        for i, token in enumerate(self.editor.ORIGINALS):
            ui.items.setCurrentRow(i)
            self.assertEqual(ui.selected, token)
            self.assertFalse(ui.preview.image.isNull())
            self.assertIsNone(ui.player)
        ui.search.setText("cArBoN")
        self.assertEqual(ui.selected, "carbon")
        ui.fav.click()
        ui.search.clear()
        ui.category_box.setCurrentIndex(3)
        self.assertEqual(ui.selected, "carbon")
        ui.fav.click()
        self.assertFalse(ui.apply.isEnabled())
        ui.category_box.setCurrentIndex(0)
        ui.apply.click()
        self.assertEqual(ui.token, "horizon")

    def test_reset(self):
        self.ui.reset.click()
        self.assertEqual(self.ui.token, "default")

    def test_legacy_and_symlinks(self):
        ui = self.ui
        legacy = self.folder / ("a"*32 + "-15")
        legacy.mkdir()
        shutil.copyfile(self.editor.ART / "eclipse.jpg", legacy / "001.jpg")
        (self.folder / ("b"*32 + "-15")).symlink_to(legacy)
        bad = self.folder / ("c"*32 + "-v7")
        bad.mkdir()
        (bad / "meta.json").write_text("not json")
        ui.refresh()
        self.assertEqual(ui.items.count(), 6)
        ui.items.setCurrentRow(5)
        self.assertEqual(ui.selected, legacy.name)
        ui.apply.click()
        self.assertEqual(ui.token, legacy.name)

    def test_cancel_probe(self):
        def interrupted(path, cancelled):
            while not cancelled():
                time.sleep(.01)
            raise InterruptedError

        with patch.object(self.editor.media, "probe", interrupted):
            self.ui.open_source(Path("not-opened.mp4"))
            self.assertFalse(self.ui.apply.isEnabled())
            self.ui.cancel.click()
            self.wait()
            self.assertFalse(self.ui.isVisible())
            self.assertFalse(self.ui.token)
            self.assertFalse(list(self.folder.iterdir()))

    def test_missing_file(self):
        self.ui.open_source(self.folder / "missing.mp4")
        self.wait()
        self.assertIsNone(self.ui.source)
        self.assertTrue(self.ui.notice.text())
        self.assertTrue(self.ui.choose.isEnabled())

    def test_preview_and_commit(self):
        if not (os.geteuid() and shutil.which("bwrap") and shutil.which("ffmpeg")):
            self.skipTest("Requer conta comum, Bubblewrap e FFmpeg")
        if subprocess.run(["bwrap", "--unshare-all", "--ro-bind", "/usr", "/usr", "--symlink",
                           "usr/lib", "/lib", "--symlink", "usr/lib64", "/lib64", "--",
                           "/usr/bin/true"], capture_output=True).returncode:
            self.skipTest("Namespaces indisponíveis")
        ui = self.ui
        source = self.editor.ART / "orbit.mp4"
        ui.open_source(source)
        self.wait()
        self.assertEqual(ui.source, source, ui.notice.text())
        ui.start.setValue(1.5)
        ui.end.setValue(1)
        self.assertFalse(ui.prepare_btn.isEnabled())
        ui.end.setValue(3.5)
        ui.poster.setValue(2.0)
        self.wait()
        self.assertFalse(ui.preview.image.isNull())
        self.assertFalse(ui.apply.isEnabled())
        self.assertIn("MiB", ui.estimate.text())
        self.assertNotIn("max_mib", ui.options())
        ui.prepare_btn.click()
        self.wait()
        self.assertTrue(ui.pending, ui.notice.text())
        self.assertNotEqual(ui.player.source().toLocalFile(), str(source))
        self.wait(lambda: ui.player.position() > 80)
        ui.play.click()
        self.assertFalse(ui.player.isPlaying())
        self.assertFalse((self.folder / ui.pending).exists())
        ui.collection.click()
        ui.edit.click()
        self.assertTrue(ui.apply.isEnabled())
        ui.apply.click()
        self.assertTrue((self.folder / ui.token / "video.mp4").is_file())
        self.assertTrue(source.is_file())


if __name__ == "__main__":
    unittest.main()
