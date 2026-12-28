"""Real Qt Quick playback, no Plasma impersonation or authentication."""
import os
from pathlib import Path
import tempfile
import unittest
os.environ.update(QT_QPA_PLATFORM='offscreen', QT_QUICK_BACKEND='software')
from PySide6.QtCore import QUrl
from PySide6.QtGui import QGuiApplication
from PySide6.QtQuick import QQuickView
from PySide6.QtTest import QTest

ROOT = Path(__file__).resolve().parents[2]
SHARE = ROOT / 'linux/overlay/usr/share'
UI = SHARE / 'plasma/wallpapers/org.cezbyte.motion/contents/ui'
BG = ROOT / 'desktop/overlay/usr/share/wallpapers/ZyOS-BlackGlass/contents/images/2560x1440.jpg'
APP = QGuiApplication([])


class Surface(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        os.environ['XDG_DATA_HOME'] = self.temp.name
        self.view = QQuickView()
        self.addCleanup(self.view.close)
        self.view.setInitialProperties(dict(width=480, height=270, clipId='horizon', rate=15,
            stock=QUrl.fromLocalFile(str(SHARE/'zyos/motion')+'/'), fallback=QUrl.fromLocalFile(str(BG)),
            crop=True, play=False))
        self.view.setSource(QUrl.fromLocalFile(str(UI/'Motion.qml')))
        self.assertFalse(self.view.errors())
        self.view.show()
        self.item = self.view.rootObject()
        QTest.qWait(280)

    def test_play_static_and_hide(self):
        poster = self.view.grabWindow()
        self.assertFalse(poster.isNull())
        self.assertFalse(self.item.property('active'))
        self.item.setProperty('play', True)
        QTest.qWait(1250)
        self.assertTrue(self.item.property('active'))
        moving = self.view.grabWindow()
        QTest.qWait(420)
        self.assertNotEqual(moving, self.view.grabWindow())
        self.item.setProperty('play', False)
        QTest.qWait(310)
        self.assertFalse(self.item.property('active'))
        self.assertEqual(self.view.grabWindow(), poster)
        self.item.setProperty('play', True)
        self.view.hide()
        QTest.qWait(100)
        self.assertFalse(self.item.property('active'))

    def test_removed_and_invalid(self):
        self.item.setProperty('play', True)
        self.item.setProperty('clipId', 'a'*32+'-v7')
        QTest.qWait(250)
        self.assertTrue(self.item.property('failed'))
        self.assertFalse(self.item.property('active'))
        for token in ('../escape', 'https://invalid', 'file:///etc/passwd', ''):
            self.item.setProperty('clipId', token)
            self.assertTrue(self.item.property('file').isEmpty())
            self.assertFalse(self.item.property('active'))

    def test_landing_releases_decoder(self):
        self.item.setProperty('settle', True)
        self.item.setProperty('play', True)
        QTest.qWait(550)
        self.assertTrue(self.item.property('active'))
        QTest.qWait(1700)
        self.assertFalse(self.item.property('active'))
        self.assertFalse(self.item.property('failed'))


if __name__ == '__main__':
    unittest.main()
