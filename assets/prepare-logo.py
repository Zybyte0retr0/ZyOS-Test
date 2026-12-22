#!/usr/bin/env python3
"""Recorta o fundo preto da logo oficial (requer numpy e Pillow, fora do build).

    python3 assets/prepare-logo.py

Gera cezbyte-logo.png (boot) e os ícones "zyos" do overlay.

Entrada: cezbyte-logo-original.webp, fornecida pelo proprietário. A esfera preta
é preservada: só sai o preto ligado à borda ou aos vãos entre os anéis.
"""
from pathlib import Path
from collections import deque

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
SIZE = 1024
# Um ponto em cada vão fechado pelos anéis e pela esfera, na imagem de 1024 px.
HOLES = [(700, 180), (190, 400), (330, 810), (860, 600)]
FLOOR, SOLID = 14, 60

image = np.asarray(Image.open(HERE / "cezbyte-logo-original.webp").convert("RGB")).astype(float)
assert image.shape == (SIZE, SIZE, 3)
light = image.max(axis=2)
outside = np.zeros((SIZE, SIZE), bool)
queue = deque([(0, 0), (SIZE - 1, 0), (0, SIZE - 1), (SIZE - 1, SIZE - 1), *HOLES])
while queue:
    x, y = queue.popleft()
    if 0 <= x < SIZE and 0 <= y < SIZE and not outside[y, x] and light[y, x] <= FLOOR:
        outside[y, x] = True
        queue.extend(((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)))
# Faixa de transição de poucos pixels, para a borda não ficar serrilhada.
near = outside.copy()
for _ in range(4):
    grown = near.copy()
    grown[1:] |= near[:-1]; grown[:-1] |= near[1:]
    grown[:, 1:] |= near[:, :-1]; grown[:, :-1] |= near[:, 1:]
    near = grown
alpha = np.ones((SIZE, SIZE))
alpha[near] = np.clip((light[near] - FLOOR) / (SOLID - FLOOR), 0, 1)
alpha[outside] = 0
color = np.clip(image / np.maximum(alpha, 1e-3)[..., None], 0, 255)
color[alpha == 0] = 0
result = Image.fromarray(np.dstack([color, alpha * 255]).round().astype("uint8"), "RGBA")
# 256 px bastam para o boot; os ícones têm tamanhos próprios para não perder nitidez.
result.resize((256, 256), Image.LANCZOS).save(HERE / "cezbyte-logo.png", optimize=True)
for size in (22, 32, 48, 64, 128, 256, 512):
    folder = HERE.parent / f"desktop/overlay/usr/share/icons/hicolor/{size}x{size}/apps"
    folder.mkdir(parents=True, exist_ok=True)
    result.resize((size, size), Image.LANCZOS).save(folder / "zyos.png", optimize=True)
