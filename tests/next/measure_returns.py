"""Repeat the actual desktop landing in a single software Qt Quick process."""
import argparse
import json
from pathlib import Path
import time

from measure_motion import APP, BG, SHARE, UI, QQuickView, QUrl, QMediaPlayer, QTest, rss, qVersion


def measure(cycles):
    view = QQuickView()
    view.setInitialProperties(dict(clipId='orbit', rate=15, play=False, settle=True,
        crop=True, width=1280, height=800, stock=QUrl.fromLocalFile(str(SHARE/'zyos/motion')+'/'),
        fallback=QUrl.fromLocalFile(str(BG))))
    view.setSource(QUrl.fromLocalFile(str(UI/'Motion.qml')))
    if view.errors():
        raise RuntimeError(view.errors())
    view.show()
    QTest.qWait(400)
    item = view.rootObject()
    readings = []
    for cycle in range(1, cycles + 1):
        start = time.monotonic()
        item.setProperty('play', True)
        QTest.qWait(800)
        players = item.findChildren(QMediaPlayer)
        if len(players) != 1 or players[0].position() <= 0:
            raise RuntimeError(f'Sem reprodução no ciclo {cycle}')
        del players
        while not item.property('ended') and time.monotonic() - start < 4:
            QTest.qWait(20)
        if not item.property('ended') or item.property('failed'):
            raise RuntimeError(f'Transição incompleta no ciclo {cycle}')
        item.setProperty('play', False)
        QTest.qWait(350)
        if item.findChildren(QMediaPlayer) or item.property('active'):
            raise RuntimeError(f'Player residual no ciclo {cycle}')
        readings.append(rss())
        print(json.dumps(dict(qt=qVersion(), cycle=cycle, rss_MiB=readings[-1],
            threads=len(list(Path('/proc/self/task').iterdir())),
            descriptors=len(list(Path('/proc/self/fd').iterdir())))), flush=True)
    view.close()
    # Compare after warming caches, with the same tolerance as the long loop probe.
    if readings[-1] - readings[4] > 64:
        raise RuntimeError(f'Crescimento superior a 64 MiB entre retornos 5 e {cycles}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--cycles', type=int, default=40)
    args = parser.parse_args()
    if args.cycles < 6:
        parser.error('São necessários pelo menos seis ciclos')
    measure(args.cycles)
