#!/usr/bin/env python3
"""Exporta CEZBYTE.svg (fonte editável) para o PNG 3840x2160 versionado.

Requer PySide6 (QtSvg) e numpy; não faz parte de `make theme` nem do build da ISO.
O desenho é feito em 16 bits por canal e reduzido com pontilhado ordenado,
o que evita faixas visíveis nos gradientes escuros.
"""
from pathlib import Path
import sys

import numpy as np
from PySide6.QtCore import QByteArray, Qt
from PySide6.QtGui import QColor, QGuiApplication, QImage, QPainter
from PySide6.QtSvg import QSvgRenderer

FOLDER = Path(__file__).resolve().parents[1] / "overlay/usr/share/wallpapers/ZyOS"


def bayer(order):
    matrix = np.zeros((1, 1))
    for _ in range(order):
        matrix = np.block([[4 * matrix, 4 * matrix + 2], [4 * matrix + 3, 4 * matrix + 1]])
    return (matrix + 0.5) / matrix.size


def main():
    app = QGuiApplication(sys.argv[:1])
    renderer = QSvgRenderer(QByteArray((FOLDER / "CEZBYTE.svg").read_bytes()))
    assert renderer.isValid()
    image = QImage(3840, 2160, QImage.Format.Format_RGBX64)
    image.fill(QColor("#0A0A0B"))
    painter = QPainter(image)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    renderer.render(painter)
    painter.end()
    deep = np.frombuffer(image.constBits(), np.uint16).reshape(2160, 3840, 4)[:, :, :3]
    threshold = np.tile(bayer(3), (270, 480))[:, :, None]
    flat = np.floor(deep / 257.0 + threshold).clip(0, 255).astype(np.uint8)
    out = QImage(flat.tobytes(), 3840, 2160, 3840 * 3, QImage.Format.Format_RGB888)
    assert out.save(str(FOLDER / "CEZBYTE.png"), "PNG", 0)
    print((FOLDER / "CEZBYTE.png").stat().st_size, "bytes")


if __name__ == "__main__":
    main()
