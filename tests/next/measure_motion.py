"""Local Qt software-backend probe. No claims about physical display or GPU."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time

from test_motion_surface import APP, BG, SHARE, UI, QQuickView, QUrl
from PySide6.QtCore import QObject, qVersion
from PySide6.QtMultimedia import QMediaPlayer
from PySide6.QtTest import QTest


def rss():
    line = next(s for s in Path('/proc/self/status').read_text().splitlines() if s.startswith('VmRSS:'))
    return round(int(line.split()[1])/1024, 1)


def interval(seconds):
    wall, cpu = time.monotonic(), time.process_time()
    QTest.qWait(round(1000 * seconds))
    delta = time.monotonic() - wall
    return dict(cpu_pct=round((time.process_time()-cpu)/delta*100, 1),
                rss_MiB=rss(), seconds=round(delta, 3))


def measure(height, fps, seconds):
    with tempfile.TemporaryDirectory() as base:
        os.environ['XDG_DATA_HOME'] = base
        token = 'b'*32+'-v7'
        folder = Path(base)/'zyos-motion'/token
        folder.mkdir(parents=True)
        if (height, fps) == (720, 24):
            for src, dest in [('orbit.jpg', 'poster.jpg'), ('orbit.mp4', 'video.mp4')]:
                shutil.copyfile(SHARE/'zyos/motion'/src, folder/dest)
        else:
            subprocess.run(['ffmpeg','-loglevel','error','-f','lavfi','-i',
                            f'testsrc2=size={height*16//9}x{height}:rate={fps}:duration=2',
                            '-c:v','libx264','-threads','3','-preset','ultrafast','-pix_fmt','yuv420p',
                            folder/'video.mp4'], check=True)
            subprocess.run(['ffmpeg','-loglevel','error','-i', folder/'video.mp4',
                            '-frames:v','1',folder/'poster.jpg'],check=True)
        view = QQuickView()
        view.setInitialProperties(dict(clipId=token, rate=15, play=False, crop=True, width=1280,
                                       height=720, fallback=QUrl.fromLocalFile(str(BG))))
        view.setSource(QUrl.fromLocalFile(str(UI/'Motion.qml')))
        if view.errors():
            raise RuntimeError(view.errors())
        view.show()
        QTest.qWait(500)
        item = view.rootObject()
        idle = interval(2)
        start = time.monotonic()
        item.setProperty('play', True)
        while time.monotonic()-start < 5:
            QTest.qWait(5)
            if any(o.property('painted') is True for o in item.findChildren(QObject)):
                break
        else:
            raise RuntimeError('Sem primeiro quadro')
        first = round((time.monotonic()-start)*1000)
        raster = next(o for o in item.findChildren(QObject) if o.property('converted') is not None)
        warm = interval(4)
        initial = raster.property('delivered')
        converted = raster.property('converted')
        warm['frames'] = initial
        playing = interval(seconds)
        playing['frames'] = raster.property('delivered') - initial
        playing['converted'] = raster.property('converted') - converted
        if seconds >= 30 and playing['rss_MiB'] - warm['rss_MiB'] > 64:
            raise RuntimeError('Crescimento da memória após aquecimento')
        if playing['converted'] < 2 or playing['frames'] < 2:
            raise RuntimeError('Nenhuma amostra do decodificador')
        start = time.monotonic()
        item.setProperty('play', False)
        while time.monotonic()-start < 3 and item.findChildren(QMediaPlayer):
            QTest.qWait(5)
        if item.findChildren(QMediaPlayer):
            raise RuntimeError('Saída de vídeo ainda presente')
        stop = round((time.monotonic()-start)*1000)
        QTest.qWait(300)
        after = interval(3)
        if item.findChildren(QMediaPlayer) or item.property('active'):
            raise RuntimeError('Reprodução residual')
        print(json.dumps(dict(qt=qVersion(), source_height=height, source_fps=fps, output='1280x720',
                              static=idle, first_ms=first, warm=warm, playing=playing, unload_ms=stop, after=after)))
        view.close()


if __name__ == '__main__':
    measure(*(int(x) for x in sys.argv[1:]))
