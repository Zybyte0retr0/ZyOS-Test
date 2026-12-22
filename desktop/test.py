"""Testes locais de layout e contratos. Não substituem a sessão Plasma real."""
import configparser
import os
from pathlib import Path
import runpy
import tempfile
from unittest.mock import patch

os.environ["QT_QPA_PLATFORM"] = "offscreen"
overlay = Path(__file__).resolve().parent / "overlay"
desk = runpy.run_path(str(overlay / "usr/local/bin/zyos-desktop"))
app = desk["QApplication"]([])
for mode, expected in [(True, 25), (False, 11)]:
    window = desk["Central"](mode)
    window.show()
    app.processEvents()
    buttons = window.findChildren(desk["QPushButton"])
    assert len(buttons) == expected
    assert not window.grab().isNull()
    with patch.object(window, "launch") as launch:
        for button in buttons[:-1]:
            button.click()
        assert launch.call_count == expected - 1
    buttons[-1].click()
    assert not window.isVisible()
with tempfile.TemporaryDirectory() as folder:
    root = Path(folder)
    marker = root / "primeira-sessao"
    marker.touch()
    with patch("subprocess.run") as run:
        assert desk["initialize"](root)
        assert not desk["initialize"](root)
        assert run.call_count == 2
assert (overlay / desk["WALL"].lstrip("/")).is_file()


def luminance(value):
    levels = [int(n) / 255 for n in value.split(",")]
    linear = [x / 12.92 if x <= .04045 else ((x + .055) / 1.055)**2.4 for x in levels]
    return sum(x * w for x, w in zip(linear, [.2126, .7152, .0722]))


for name in ["ZyOSNoite", "ZyOSDia"]:
    theme = configparser.ConfigParser()
    theme.read(overlay / f"usr/share/color-schemes/{name}.colors")
    ratios = []
    for group in ["Window", "Button", "View", "Selection", "Tooltip"]:
        palette = theme["Colors:" + group]
        values = [luminance(palette[key]) for key in ("ForegroundNormal", "BackgroundNormal")]
        ratios.append((max(values)+.05) / (min(values)+.05))
    assert min(ratios) >= 4.5
    print(name, "menor contraste nominal", round(min(ratios), 2))
print("OK · janelas, ações, primeira sessão e contraste nominal")
