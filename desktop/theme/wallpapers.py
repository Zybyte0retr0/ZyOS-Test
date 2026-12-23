#!/usr/bin/env python3
"""Gera a coleção de papéis de parede CEZBYTE (requer numpy e Pillow).

    python3 desktop/theme/wallpapers.py                 coleção completa
    python3 desktop/theme/wallpapers.py --only obsidian --size 1280x800 --out DIR

Tudo é calculado aqui: não há foto, textura ou arte de terceiros. Os tamanhos
versionados são Full HD, QHD, 4K e 16:10.
"""
import argparse
import json
from pathlib import Path
import sys

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
TOKENS = json.loads((HERE / "tokens.json").read_text(encoding="utf-8"))["colors"]
SIZES = ((1920, 1080), (2560, 1440), (3840, 2160), (2560, 1600))


def linear(value):
    channel = np.array([int(value[i:i + 2], 16) for i in (1, 3, 5)]) / 255
    return channel ** 2.2


GOLD, RED, COOL = linear(TOKENS["accent"]), linear(TOKENS["danger"]), linear("#8C96AA")


def smooth(low, high, value):
    t = np.clip((value - low) / (high - low), 0, 1)
    return t * t * (3 - 2 * t)


def grid(width, height):
    """Coordenadas com altura de -1 a 1; a largura acompanha a proporção."""
    y, x = np.mgrid[0:height, 0:width].astype(np.float32)
    return (2 * x - width + 1) / height, (2 * y - height + 1) / height


def tint(amount, color):
    return amount[..., None] * color


def noise(x, y, seed):
    """Ruído de valor suave e contínuo."""
    table = np.random.default_rng(seed).random((256, 256)).astype(np.float32)
    ix, iy = np.floor(x).astype(int), np.floor(y).astype(int)
    fx, fy = x - ix, y - iy
    fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)

    def at(dx, dy):
        return table[(iy + dy) & 255, (ix + dx) & 255]
    top = at(0, 0) * (1 - fx) + at(1, 0) * fx
    return top * (1 - fy) + (at(0, 1) * (1 - fx) + at(1, 1) * fx) * fy


def fractal(x, y, seed, octaves=4):
    return sum(noise(x * 2 ** i, y * 2 ** i, seed + i) / 2 ** (i + 1) for i in range(octaves))


def rounded_box(x, y, cx, cy, w, h, radius, angle):
    c, s = np.cos(angle), np.sin(angle)
    px, py = (x - cx) * c + (y - cy) * s, -(x - cx) * s + (y - cy) * c
    qx, qy = np.abs(px) - w + radius, np.abs(py) - h + radius
    outside = np.hypot(np.maximum(qx, 0), np.maximum(qy, 0))
    return outside + np.minimum(np.maximum(qx, qy), 0) - radius, px / w, py / h


def black_glass(x, y):
    image = tint(0.0035 + 0.012 * np.exp(-((x - 0.5) ** 2 + (y + 0.7) ** 2) / 1.4), COOL)
    image += tint(0.05 * np.exp(-((x - 0.95) ** 2 * 1.6 + (y - 0.35) ** 2 * 3)), GOLD)
    for i, (cx, cy, w, h, light) in enumerate(((0.02, 0.10, 0.62, 0.80, 0.25), (0.52, -0.02, 0.62, 0.80, 0.55),
                                               (1.05, -0.14, 0.62, 0.80, 1.0))):
        d, u, v = rounded_box(x, y, cx, cy, w, h, 0.16, 0.42)
        inside = smooth(0.003, -0.003, d)
        shade = np.exp(-np.maximum(d, 0) * 6) * 0.55 * (1 - inside)
        image *= (1 - shade)[..., None]
        # Vidro fumê: escurece o que está atrás e devolve um brilho largo no alto.
        body = image * 0.42 + tint(0.004 + 0.016 * np.clip(-v * 0.6 + u * 0.35 + 0.25, 0, 1) ** 2, COOL)
        body += tint(0.05 * light * np.exp(d * 9) * np.clip(u * 0.7 + v * 0.5, 0, 1) ** 2, GOLD)
        image = image * (1 - inside)[..., None] + body * inside[..., None]
        edge = np.exp(-(d / 0.0028) ** 2)
        facing = np.clip(u * 0.75 + v * 0.55, 0, 1) ** 2.2
        image += tint(edge * (0.05 + 0.10 * np.clip(-v * 0.8 - u * 0.2, 0, 1)), COOL)
        image += tint(edge * facing * light * 0.9, GOLD)
        if i == 2:
            low = np.clip(v - 0.45, 0, 1) * np.clip(0.25 - u, 0, 1)
            image += tint(edge * low * 2.4, RED)
    return image


def obsidian(x, y):
    rng = np.random.default_rng(11)
    # Pontos com distância mínima: lascas de tamanho parecido, sem faces degeneradas.
    points = np.empty((0, 2))
    for candidate in np.stack([rng.uniform(-2.1, 2.1, 900), rng.uniform(-1.3, 1.3, 900)], 1):
        if not len(points) or np.min(np.hypot(*(points - candidate).T)) > 0.36:
            points = np.vstack([points, candidate])
    wx = x + 0.05 * (fractal(x * 3, y * 3, 3) - 0.5)
    first = np.full(x.shape, 9.0, np.float32)
    second, owner = first.copy(), np.zeros(x.shape, int)
    for i, (px, py) in enumerate(points):
        d = np.hypot((wx - px) * 0.8 + (y - py) * 0.35, (y - py) * 0.62 - (wx - px) * 0.2)
        closer = d < first
        second = np.where(closer, first, np.minimum(second, d))
        owner = np.where(closer, i, owner)
        first = np.where(closer, d, first)
    angle = rng.uniform(0, 2 * np.pi, len(points))
    slope = np.sin(angle)[owner] * (wx - points[owner, 0]) + np.cos(angle)[owner] * (y - points[owner, 1])
    facet = np.clip(0.5 + slope * 1.6 + rng.uniform(-0.3, 0.3, len(points))[owner], 0, 1)
    ripple = 0.5 + 0.5 * np.sin(first * 95 + fractal(x * 4, y * 4, 7) * 9)
    key = np.exp(-((x - 0.7) ** 2 + (y + 0.55) ** 2) / 1.3)
    image = tint(0.003 + facet ** 3 * (0.012 + 0.05 * key) * (0.86 + 0.14 * ripple), COOL)
    edge = np.exp(-((second - first) / 0.007) ** 2)
    image += tint(edge * key * facet * 0.45, GOLD) + tint(edge * 0.012, COOL)
    image += tint(edge * facet * np.exp(-((x + 0.95) ** 2 + (y - 0.65) ** 2) / 0.10) * 0.4, RED)
    return image


def golden_horizon(x, y):
    radius, cy = 3.2, 3.52
    d = np.hypot(x - 0.1, y - cy) - radius
    falloff = np.exp(-((x - 0.55) / 0.85) ** 2)
    sky = smooth(-0.002, 0.004, d)
    above = np.maximum(d, 0)
    image = tint(sky * (0.0035 + 0.010 * np.exp(-above * 2.2)), COOL)
    image += tint(sky * falloff * (0.55 * np.exp(-above * 34) + 0.13 * np.exp(-above * 6.5)), GOLD)
    image += tint(sky * np.exp(-((x + 0.62) / 0.42) ** 2) * (0.20 * np.exp(-above * 30)), RED)
    image += tint(np.exp(-(d / 0.0032) ** 2) * (0.05 + 1.5 * falloff), linear(TOKENS["accentSoft"]))
    ground = (1 - sky) * np.exp(np.minimum(d, 0) * 5) * (0.008 + 0.03 * falloff)
    return image + tint(ground, GOLD * 0.4 + COOL * 0.6)


def crimson_core(x, y):
    cx, cy, radius = 0.55, 0.0, 0.52
    dx, dy = x - cx, y - cy
    distance = np.hypot(dx, dy)
    z = np.sqrt(np.maximum(radius ** 2 - distance ** 2, 0)) / radius
    inside = smooth(radius + 0.003, radius - 0.003, distance)
    image = tint(np.full(x.shape, 0.003, np.float32), COOL) + tint(0.016 * np.exp(-np.maximum(distance - radius, 0) * 5.5), RED * 0.75)
    rim = (1 - z) ** 3.2
    lit = np.clip((dx * 0.55 - dy * 0.75) / radius * 0.8 + 0.35, 0, 1)
    ball = tint(0.004 + 0.07 * np.clip(z * 0.6 + (-dy * 0.8 - dx * 0.4) / radius * 0.75 - 0.35, 0, 1) ** 3, COOL)
    ball += tint(rim * (0.08 + 0.5 * (1 - lit)), RED) + tint(rim * lit ** 3 * 0.75, GOLD)
    core = np.exp(-(distance / 0.15) ** 2) * 0.10
    ball += tint(core, RED)
    image = image * (1 - inside)[..., None] + ball * inside[..., None]
    for tilt, size, squash, color, power in ((-0.42, 0.86, 0.26, GOLD, 0.8), (0.72, 0.98, 0.20, COOL, 0.35)):
        c, s = np.cos(tilt), np.sin(tilt)
        u, v = dx * c + dy * s, (-dx * s + dy * c) / squash
        ring = np.hypot(u, v)
        line = np.exp(-((ring - size) / (0.007 / np.maximum(np.hypot(u, v * 1 / squash) / size, 0.4))) ** 2)
        front = np.where(v > 0, 1.0, 1 - inside)
        image += tint(line * front * power * (0.18 + 0.82 * smooth(-0.6, 0.9, u / size)), color)
    return image


def carbon(x, y):
    u, v = (x + y) * 13, (x - y) * 13
    cell = (np.floor(u / 2) + np.floor(v / 2)).astype(int) & 1
    along = np.where(cell, u, v)
    across = np.where(cell, v, u)
    curve = np.sin(np.pi * (across / 2 % 1))
    fiber = 0.86 + 0.14 * np.sin(along * 0 + across * 34)
    twist = 0.5 + 0.5 * np.cos(np.pi * 2 * (along / 2 % 1 - 0.5))
    sheen = np.exp(-(((x * 0.62 + y * 0.78) - 0.25) / 0.55) ** 2)
    weave = curve ** 1.4 * fiber * (0.35 + 0.65 * np.where(cell, twist, 1 - 0.5 * twist))
    image = tint(0.0025 + weave * (0.006 + 0.045 * sheen), COOL)
    image += tint(weave * np.exp(-((x - 1.25) ** 2 + (y - 0.85) ** 2) / 0.65) * 0.16, GOLD)
    image += tint(weave * np.exp(-((x + 1.55) ** 2 + (y + 0.9) ** 2) / 0.30) * 0.08, RED)
    return image * np.clip(1.15 - 0.28 * (x * x * 0.4 + y * y), 0.35, 1)[..., None]


def liquid_metal(x, y):
    # Camadas de metal líquido sobrepostas: cada onda sombreia a de trás e recebe luz na crista.
    image = tint(0.003 + 0.010 * smooth(0.9, -1.0, y), COOL)
    sway = 0.06 * np.sin(1.7 * x + 0.6)
    for i in range(9):
        lift = -0.80 + i * 0.235
        crest = (lift + sway + (0.17 + 0.012 * i) * np.sin(1.15 * x + 0.42 * i + 0.4)
                 + 0.075 * np.sin(2.35 * x - 0.55 * i + 1.2))
        slope = ((0.17 + 0.012 * i) * 1.15 * np.cos(1.15 * x + 0.42 * i + 0.4)
                 + 0.075 * 2.35 * np.cos(2.35 * x - 0.55 * i + 1.2))
        d = (y - crest) / np.sqrt(1 + slope ** 2)
        image *= (1 - 0.75 * np.exp(-np.maximum(-d, 0) * 13) * (d < 0))[..., None]
        inside = smooth(-0.0015, 0.0015, d)
        depth = np.maximum(d, 0)
        facing = np.clip(0.55 - slope * 0.9, 0, 1)
        body = tint(0.0025 + facing * (0.050 * np.exp(-depth * 9) + 0.022 * np.exp(-((depth - 0.13) / 0.05) ** 2)), COOL)
        warm = np.exp(-((x - 0.95 + 0.12 * i) / 0.62) ** 2) * smooth(1, 5, i)
        body += tint(warm * (0.16 * np.exp(-depth * 16) + 0.03 * np.exp(-depth * 4)), GOLD)
        image = image * (1 - inside)[..., None] + body * inside[..., None]
        line = np.exp(-(d / 0.0022) ** 2)
        image += tint(line * facing * 0.16, COOL) + tint(line * warm * 0.9, GOLD)
        if i == 6:
            image += tint(line * np.exp(-((x + 1.0) / 0.38) ** 2) * 0.8, RED)
    return image


def dark_architecture(x, y):
    image = tint(np.full(x.shape, 0.0025, np.float32), COOL)
    vx, floor = 0.42, 0.42
    glow = np.exp(-((x - vx) / 0.34) ** 2 - ((y - 0.10) / 0.9) ** 2)
    image += tint(glow * 0.035, GOLD)
    slit = np.exp(-((x - vx) / 0.010) ** 4) * smooth(-0.78, -0.72, y) * smooth(floor + 0.004, floor, y)
    for i in range(1, 8):
        # Planos verticais em perspectiva, do fundo para a frente.
        half = 0.05 + 0.055 * i ** 1.55
        for side in (-1, 1):
            edge = side * (x - vx) - half
            wall = smooth(0, 0.003, edge)
            ground = floor + 0.035 * i ** 1.35
            wall = wall * smooth(ground + 0.002, ground - 0.002, y)
            tone = 0.004 + 0.02 * np.exp(-np.maximum(edge, 0) * 8 / half) / i ** 0.4
            image = image * (1 - wall)[..., None] + tint(wall * tone, COOL)
            face = np.exp(-(edge / (0.0022 + 0.0004 * i)) ** 2) * smooth(ground, ground - 0.01, y)
            image += tint(face * (0.62 / i ** 0.9), GOLD if (side > 0 or i % 3) else RED)
    below = smooth(floor, floor + 0.01, y)
    depth = np.maximum(y - floor, 1e-3)
    reflection = np.exp(-((x - vx) / (0.018 + depth * 0.22)) ** 2) * np.exp(-depth * 2.4)
    image += tint(below * reflection * 0.20, GOLD) + tint(slit * 1.6, linear(TOKENS["accentSoft"]))
    return image


COLLECTION = {
    "BlackGlass": ("ZyOS Black Glass", black_glass),
    "Obsidian": ("ZyOS Obsidian", obsidian),
    "GoldenHorizon": ("ZyOS Golden Horizon", golden_horizon),
    "CrimsonCore": ("ZyOS Crimson Core", crimson_core),
    "Carbon": ("ZyOS Carbon", carbon),
    "LiquidMetal": ("ZyOS Liquid Metal", liquid_metal),
    "DarkArchitecture": ("ZyOS Dark Architecture", dark_architecture),
}


def render(draw, width, height):
    x, y = grid(width, height)
    value = np.clip(draw(x, y), 0, None)
    value = value * (1 + value / 1.8) / (1 + value)
    pixels = 255 * np.clip(value, 0, 1) ** (1 / 2.2)
    # Grão mínimo contra faixas nos degradês escuros.
    pixels += np.random.default_rng(1).normal(0, 0.9, value.shape[:2])[..., None]
    return Image.fromarray(np.clip(pixels + 0.5, 0, 255).astype(np.uint8))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--only", choices=sorted(COLLECTION), action="append")
    parser.add_argument("--size", help="LARGURAxALTURA, para prévia")
    parser.add_argument("--out", type=Path, default=HERE.parent / "overlay/usr/share/wallpapers")
    options = parser.parse_args()
    sizes = [tuple(map(int, options.size.split("x")))] if options.size else SIZES
    for name in options.only or COLLECTION:
        title, draw = COLLECTION[name]
        package = options.out / f"ZyOS-{name}"
        folder = package / "contents/images"
        folder.mkdir(parents=True, exist_ok=True)
        for width, height in sizes:
            render(draw, width, height).save(folder / f"{width}x{height}.jpg", quality=91, subsampling=0, optimize=True)
        with Image.open(folder / f"{sizes[0][0]}x{sizes[0][1]}.jpg") as image:
            image.resize((500, 281), Image.LANCZOS).save(package / "contents/screenshot.jpg", quality=88)
        (package / "metadata.json").write_text(json.dumps({"KPlugin": {
            "Authors": [{"Name": "CEZBYTE"}], "Id": f"ZyOS-{name}", "License": "CC-BY-SA-4.0", "Name": title}},
            ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(name, f"{sum(f.stat().st_size for f in folder.iterdir()) / 1e6:.1f} MB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
