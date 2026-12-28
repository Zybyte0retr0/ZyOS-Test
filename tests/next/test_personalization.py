"""Testes locais sem sessão Plasma. Para executar a prévia, use PyQt6 >= 6.8."""
import json
import os
from pathlib import Path
import runpy
import shutil
import subprocess
import tempfile
import unittest
from unittest.mock import patch
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[2]
USR = ROOT / "linux/overlay/usr"
PLUGIN = USR / "share/plasma/wallpapers/org.cezbyte.motion"
WIDGETS = USR / "local/bin/zyos-widgets"
MOTION = runpy.run_path(str(USR / "local/bin/zyos-motion"))


class Personalization(unittest.TestCase):
    def test_defaults(self):
        meta = json.loads((PLUGIN / "metadata.json").read_text())
        self.assertEqual(meta["KPackageStructure"], "Plasma/Wallpaper")
        self.assertEqual(meta["KPlugin"]["Id"], PLUGIN.name)
        cfg = ET.parse(PLUGIN / "contents/config/main.xml")
        entries = {e.attrib["name"]: e.find("{*}default").text for e in cfg.findall(".//{*}entry")}
        self.assertEqual(entries, {"Clip": None, "Rate": "15", "Crop": "true", "Economy": "true",
                                  "Center": "false", "Focal": "50", "Repeat": "0",
                                  "Transition": "0", "Shade": "0", "Still": "false"})
        locker = (ROOT / "desktop/overlay/etc/skel/.config/kscreenlockerrc").read_text()
        self.assertIn("WallpaperPlugin=org.kde.image", locker)
        self.assertNotIn(PLUGIN.name, locker)

    def test_widgets(self):
        with tempfile.TemporaryDirectory() as d:
            stub = Path(d) / "dbus-send"
            stub.write_text('#!/bin/sh\necho "$@" >&2\n')
            stub.chmod(0o700)
            for args, expected in [([], "toggleWidgetExplorer"), (["--edit"], "variant:boolean:true"),
                                   (["--done"], "variant:boolean:false")]:
                out = subprocess.run([WIDGETS, *args], env={"PATH": d}, capture_output=True, text=True, check=True)
                self.assertIn(expected, out.stderr)
            self.assertEqual(subprocess.run([WIDGETS, "--unknown"], capture_output=True).returncode, 2)

    def test_guard(self):
        with patch("os.geteuid", return_value=0):
            with self.assertRaises(ValueError):
                MOTION["convert"](Path("/dev/null"), Path("/tmp"))

    def test_invalid_sources(self):
        with tempfile.TemporaryDirectory() as d:
            folder = Path(d)
            (folder / "link.mp4").symlink_to("/dev/zero")
            os.mkfifo(folder / "fifo.webm")
            for name in ["link.mp4", "fifo.webm", "file.m3u8", "https://example.invalid/a.mp4"]:
                with self.assertRaises((OSError, ValueError)):
                    MOTION["convert"](folder / name, folder)
            MOTION["remove"](folder)
            self.assertTrue((folder / "link.mp4").is_symlink())


@unittest.skipUnless(os.geteuid() and shutil.which("ffmpeg") and shutil.which("bwrap"),
                     "Requer usuário comum, FFmpeg 7 e Bubblewrap")
class Conversion(unittest.TestCase):
    def setUp(self):
        protocols = subprocess.check_output(["ffmpeg", "-hide_banner", "-protocols"], text=True)
        if "fd" not in protocols.split():
            self.skipTest("FFmpeg sem entrada por descritor")
        if subprocess.run(["bwrap", "--unshare-all", "--ro-bind", "/usr", "/usr",
                           "--symlink", "usr/lib", "/lib", "--symlink", "usr/lib64", "/lib64", "--", "/usr/bin/true"],
                          capture_output=True).returncode:
            self.skipTest("Namespaces indisponíveis")
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.data = Path(self.temp.name)
        self.folder = self.data / "zyos-motion"
        self.folder.mkdir(mode=0o700)

    def video(self, ext, size="320x180"):
        path = self.data / f"vídeo do teste.{ext}"
        subprocess.run(["ffmpeg", "-loglevel", "error", "-f", "lavfi", "-i",
                        f"testsrc2=duration=0.5:size={size}", "-threads", "2", path], check=True)
        return MOTION["convert"](path, self.folder)

    def test_convert_remove(self):
        for ext in ("mp4", "mkv", "webm"):
            token = self.video(ext, "3840x2160" if ext == "mp4" else "320x180")
            frames = sorted((self.folder / token).iterdir())
            self.assertIn(len(frames), range(2, 151))
            self.assertTrue(frames[0].read_bytes().startswith(b"\xff\xd8"))
            self.assertEqual(len(frames), int(token.split("-")[1]))
        MOTION["remove"](self.folder, token)
        self.assertEqual(list(self.folder.iterdir()), [self.folder / token])
        MOTION["remove"](self.folder)
        self.assertFalse(list(self.folder.iterdir()))

    def test_corrupt(self):
        corrupt = self.data / "bad.mp4"
        corrupt.write_bytes(b"#EXTM3U\nhttps://example.invalid/video.ts")
        with self.assertRaises(subprocess.CalledProcessError):
            MOTION["convert"](corrupt, self.folder)
        self.assertFalse(list(self.folder.iterdir()))

    def test_invalid_replacement(self):
        original = self.video("mp4")
        preview = self.video("mkv")
        bad = self.data / "bad.mp4"
        bad.write_bytes(b"invalid")
        with self.assertRaises(subprocess.CalledProcessError):
            MOTION["prepare"](bad, self.folder, original)
        self.assertEqual({p.name for p in self.folder.iterdir()}, {original, preview})
        new = MOTION["prepare"](self.data / "vídeo do teste.mp4", self.folder, original)
        self.assertEqual({p.name for p in self.folder.iterdir()}, {original, new})

    def test_preview(self):
        try:
            from PyQt6.QtCore import QUrl, qVersion
            from PyQt6.QtQuick import QQuickView
            from PyQt6.QtQml import QQmlAbstractUrlInterceptor
            from PyQt6.QtGui import QGuiApplication
            from PyQt6.QtTest import QTest
        except ImportError:
            self.skipTest("Prévia requer PyQt6")
        if tuple(map(int, qVersion().split(".")[:2])) < (6, 8):
            self.skipTest("Prévia requer Qt >= 6.8")
        with patch.dict(os.environ, XDG_DATA_HOME=str(self.data), QT_QPA_PLATFORM="offscreen",
                        QT_QUICK_BACKEND="software"):
            app = QGuiApplication([])
            class Overlay(QQmlAbstractUrlInterceptor):
                def intercept(self, url, kind):
                    path = url.toLocalFile()
                    if path.startswith("/usr/share/wallpapers/ZyOS-BlackGlass/"):
                        return QUrl.fromLocalFile(str(ROOT / "desktop/overlay" / path.lstrip("/")))
                    return url

            overlay = Overlay()
            view = QQuickView()
            view.engine().addUrlInterceptor(overlay)
            token = self.video("mp4")
            view.setInitialProperties(dict(clipId=token, rate=15, crop=True, play=True, width=320, height=180))
            view.setSource(QUrl.fromLocalFile(str(PLUGIN / "contents/ui/Motion.qml")))
            self.assertEqual(view.errors(), [])
            view.show()
            item = view.rootObject()
            for _ in range(40):
                QTest.qWait(50)
                if item.property("frame") > 0:
                    break
            self.assertFalse(item.property("failed"))
            self.assertGreater(item.property("frame"), 0)
            moving = view.grabWindow()
            item.setProperty("play", False)
            QTest.qWait(250)
            fallback = view.grabWindow()
            self.assertFalse(fallback.isNull())
            self.assertNotEqual(fallback, moving)
            self.assertGreater(len({fallback.pixel(x, 90) for x in range(320)}), 1)
            self.assertFalse(item.property("active"))
            item.setProperty("play", True)
            QTest.qWait(80)
            self.assertTrue(item.property("active"))
            view.hide()
            QTest.qWait(100)
            self.assertFalse(item.property("active"))
            MOTION["remove"](self.folder)
            view.show()
            QTest.qWait(220)
            self.assertTrue(item.property("failed"))
            self.assertFalse(item.property("active"))
            self.assertEqual(view.grabWindow(), fallback)
            view.close()
            view.engine().removeUrlInterceptor(overlay)


if __name__ == "__main__":
    unittest.main()
