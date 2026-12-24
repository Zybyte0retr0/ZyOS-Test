"""Testes locais de layout e contratos. Não substituem a sessão Plasma real."""
import configparser
import json
import os
from pathlib import Path
import re
import runpy
import shutil
import subprocess
import sys
import tempfile
from unittest.mock import patch

sys.dont_write_bytecode = True
os.environ["QT_QPA_PLATFORM"] = "offscreen"
here = Path(__file__).resolve().parent
overlay = here / "overlay"
desk = runpy.run_path(str(overlay / "usr/local/bin/zyos-desktop"))
app = desk["QApplication"]([])
for mode, expected in [(True, 26), (False, 12)]:
    window = desk["Central"](mode)
    about = window.findChild(desk["QLabel"], "about")
    assert about.text().startswith("ZyOS") and "Desenvolvido por: CEZBYTE" in about.text()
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
        assert run.call_args_list[0].args[0] == ["plasma-apply-colorscheme", "CEZBYTE"]
        assert run.call_args_list[1].args[0] == ["plasma-apply-wallpaperimage", desk["WALL"]]

# Folha de estilo: tokens só no CEZBYTE; reserva para JSON ausente ou inválido.
sheet_globals = desk["style_sheet"].__globals__
installed_style = sheet_globals["STYLE"]
with tempfile.TemporaryDirectory() as folder:
    broken = Path(folder) / "style.json"
    sheet_globals["STYLE"] = str(broken)
    assert desk["load_style"]() == desk["FALLBACK"]
    for text in ["{", "[]", '{"colors": {"accent": "red;}"}, "radius": {"control": "8px"}}']:
        broken.write_text(text)
        assert desk["load_style"]() == desk["FALLBACK"]
        assert desk["style_sheet"]("CEZBYTE") != desk["BASE_QSS"]
    broken.write_text('{"colors": {"accent": "#123456"}}')
    assert "#123456" in desk["style_sheet"]("CEZBYTE")
    with patch.dict(os.environ, {"XDG_CONFIG_HOME": folder}):
        for scheme in ["CEZBYTE", "ZyOSNoite", "ZyOSDia", "Personalizado"]:
            (Path(folder) / "kdeglobals").write_text(f"[General]\nColorScheme={scheme}\n")
            assert desk["active_scheme"]() == scheme
            window = desk["Central"](True)
            assert window.styleSheet() == desk["style_sheet"](scheme)
            assert (window.styleSheet() == desk["BASE_QSS"]) == (scheme != "CEZBYTE")
sheet_globals["STYLE"] = installed_style
assert "#" not in desk["BASE_QSS"].replace("QLabel#", "").replace("QPushButton#", "")
wall = overlay / desk["WALL"].lstrip("/")
assert (wall / "metadata.json").is_file() and len(list((wall / "contents/images").glob("*.jpg"))) == 4


# Perfil visual: decisão pura e sessão simulada.
visual = runpy.run_path(str(overlay / "usr/local/bin/zyos-visual"))
classify, decide, plan = visual["classify"], visual["decide"], visual["plan"]
kwin = "Compositing is active\nCompositing Type: OpenGL\nOpenGL renderer string: {}\n"
for soft in ["llvmpipe (LLVM 19.1.7, 256 bits)", "softpipe", "swrast"]:
    assert classify([kwin.format(soft)])[0] == "software"
for hard in ["virgl (AMD Radeon)", "Mesa Intel(R) UHD Graphics 620 (KBL GT2)",
             "AMD Radeon RX 6600 (radeonsi, navi23)"]:
    assert classify([kwin.format(hard)])[0] == "hardware"
assert classify(["Compositing Type: QPainter\n"])[0] == "software"
assert classify([None, "", "Compositing is not active\n"]) == ("unknown", "")
assert classify([None, "OpenGL renderer string: llvmpipe\n"])[0] == "software"
egl = ("GBM platform:\nOpenGL core profile renderer: llvmpipe\n\n"
       "Wayland platform:\nOpenGL core profile renderer: Mesa Intel(R) Xe\n\n"
       "Device platform:\nOpenGL core profile renderer: llvmpipe\n")
assert classify([None, egl]) == ("hardware", "Mesa Intel(R) Xe")
assert decide("auto", False, "hardware") == "balanceado"
assert decide("auto", False, "software") == decide("auto", False, "unknown") == "performance"
for mode in ("auto", "ultra", "balanceado", "performance"):
    assert decide(mode, True, "hardware") == "performance"
assert decide("ultra", False, "software") == "ultra"
assert decide("balanceado", False, "software") == "balanceado"
assert decide("performance", False, "hardware") == "performance"
light = {"blur": "false", "animation": "0", "konsole": "solid"}
start = {"blur": "true", "animation": None, "konsole": None}
writes, applied = plan(start, {}, light)
assert writes == light
assert plan(dict(light), applied, light)[0] == {}
assert plan(dict(light), applied, {}) == (start, {})
changed = dict(light, blur="true")
assert plan(changed, applied, light)[0] == {}
assert "blur" not in plan(changed, applied, {})[0]
assert plan(dict(start, konsole="meu"), {}, light)[0].keys() == {"blur", "animation"}
assert plan({"blur": "false"}, {}, light) == ({}, {})
assert plan({}, applied, {}) == ({}, applied)
# De performance direto para ultra: desfaz um perfil e aplica o outro sem perder o valor original.
both = {"blur": "false", "strength": None}
moved = plan(both, {"blur": {"before": "true", "set": "false"}}, {"strength": "12"})
assert moved == ({"blur": "true", "strength": "12"}, {"strength": {"before": None, "set": "12"}})
assert plan({"strength": "12"}, moved[1], {"strength": "9"}) == (
    {"strength": "9"}, {"strength": {"before": None, "set": "9"}})
assert visual["opaque_scheme"]("[General]\nBlur=true\nOpacity=0.92\nWallpaper=\n") == (
    "[General]\nBlur=false\nOpacity=1\nWallpaper=\n")


with tempfile.TemporaryDirectory() as folder:
    # O KDE guarda em kdedefaults o esquema igual ao do tema global.
    defaults = Path(folder) / "kdedefaults"
    defaults.mkdir()
    (defaults / "kdeglobals").write_text("[General]\nColorScheme=CEZBYTE\n")
    (Path(folder) / "kdeglobals").write_text("[KDE]\nSingleClick=false\n")
    with patch.dict(os.environ, {"XDG_CONFIG_HOME": folder}):
        assert desk["active_scheme"]() == "CEZBYTE"
        (Path(folder) / "kdeglobals").write_text("[General]\nColorScheme=ZyOSDia\n")
        assert desk["active_scheme"]() == "ZyOSDia"
# No formato curto o Qt 6 lê o peso na escala antiga e 400 vira negrito extremo.
for line in (overlay / "etc/skel/.config/kdeglobals").read_text().splitlines():
    if line.startswith(("font=", "fixed=")):
        font = desk["QApplication"].font()
        assert font.fromString(line.split("=", 1)[1]) and font.weight() == 400, line


class FakeSession(visual["Session"]):
    """Arquivos reais em pasta temporária; só os processos externos são simulados."""
    def __init__(self, folder):
        self.config = Path(folder) / "config"
        self.scheme = Path(folder) / "data/konsole/CEZBYTE.colorscheme"
        self.state = self.config / "zyos/visual.json"
        self.writes = []

    def read(self):
        current = {key: visual["ini_value"](visual["read_text"](self.config / name) or "", group, entry)
                   for key, (name, group, entry) in visual["CONFIG"].items()}
        current["konsole"] = visual["read_text"](self.scheme)
        return current

    def write(self, key, value):
        self.writes.append(key)
        if key == "konsole":
            return super().write(key, value)
        else:
            name, group, entry = visual["CONFIG"][key]
            values = {k: v for k, v in self.read().items()
                      if k in visual["CONFIG"] and visual["CONFIG"][k][0] == name}
            values[key] = value
            text = "".join(f"[{visual['CONFIG'][k][1]}]\n{visual['CONFIG'][k][2]}={v}\n"
                           for k, v in values.items() if v is not None)
            visual["write_text"](self.config / name, text)
        return True

    def reload(self, writes):
        pass


run_globals = visual["run"].__globals__
with tempfile.TemporaryDirectory() as folder:
    scheme = Path(folder) / "system.colorscheme"
    scheme.write_text("[General]\nBlur=true\nOpacity=0.92\n")
    session = FakeSession(folder)
    detected = ["software"]
    with patch.dict(run_globals, {"SYSTEM_SCHEME": str(scheme), "STYLE": str(Path(folder) / "none"),
                                  "safe_boot": lambda: False,
                                  "renderer": lambda attempts: (detected[0], "simulado")}):
        run = visual["run"]
        assert run(session)["profile"] == "performance"
        assert session.read()["blur"] == "false"
        assert "Opacity=1" in session.scheme.read_text()
        saved = session.state.read_text()
        session.writes.clear()
        run(session)
        assert session.writes == [] and session.state.read_text() == saved
        session.write("blur", "true")
        session.writes.clear()
        run(session)
        assert session.writes == [] and session.read()["blur"] == "true"
        detected[0] = "hardware"
        assert run(session)["profile"] == "balanceado"
        assert session.read()["blur"] == "true" and session.read()["animation"] is None
        assert not session.scheme.exists()
        assert run(session, "performance")["profile"] == "performance"
        session.writes.clear()
        assert run(session)["mode"] == "performance" and session.writes == []
        detected[0] = "software"
        assert run(session, "ultra")["profile"] == "ultra"
        assert session.read()["lamp"] == "true" and session.read()["strength"] == "12"
        assert run(session, "balanceado")["profile"] == "balanceado"
        assert session.read()["lamp"] is None and session.read()["strength"] is None
        assert run(session)["profile"] == "balanceado" and not session.scheme.exists()
        # Escolha salva pela Alpha 2 continua valendo.
        session.state.write_text(json.dumps(dict(json.loads(session.state.read_text()), mode="vidro")))
        assert run(session)["mode"] == "balanceado"
        detected[0] = "unknown"
        assert run(session, "auto")["profile"] == "performance"
        with patch.dict(run_globals, {"safe_boot": lambda: True}):
            assert run(session, "ultra")["profile"] == "performance"
            assert json.loads(session.state.read_text())["mode"] == "ultra"
    # Registro corrompido não derruba o ajuste; pedido explícito desfaz valores leves sem registro.
    for broken in ({"applied": [1]}, {"applied": {"blur": 3, "x": {"before": 1, "set": 2}}}, {"mode": 7}):
        assert visual["registered"](broken) == {}
        session.state.write_text(json.dumps(broken))
        with patch.dict(run_globals, {"SYSTEM_SCHEME": str(scheme), "STYLE": str(Path(folder) / "none"),
                                      "safe_boot": lambda: False,
                                      "renderer": lambda attempts: ("software", "simulado")}):
            assert visual["run"](session)["profile"] == "performance"
            session.state.unlink()
            assert visual["run"](session, "balanceado")["profile"] == "balanceado"
            assert {k: v for k, v in session.read().items() if v is not None} == {"blur": "true", "animation": "1"}
print("OK · perfil visual: software, hardware, indeterminado e escolha manual")


def luminance(value):
    levels = [int(n) / 255 for n in value.split(",")]
    linear = [x / 12.92 if x <= .04045 else ((x + .055) / 1.055)**2.4 for x in levels]
    return sum(x * w for x, w in zip(linear, [.2126, .7152, .0722]))


def contrast(first, second):
    high, low = sorted((luminance(first), luminance(second)), reverse=True)
    return (high + .05) / (low + .05)


for name in ["CEZBYTE", "CEZBYTEAltoContraste", "ZyOSNoite", "ZyOSDia"]:
    theme = configparser.ConfigParser()
    theme.read(overlay / f"usr/share/color-schemes/{name}.colors")
    ratios = []
    for group in ["Window", "Button", "View", "Selection", "Tooltip"]:
        palette = theme["Colors:" + group]
        values = [luminance(palette[key]) for key in ("ForegroundNormal", "BackgroundNormal")]
        ratios.append((max(values)+.05) / (min(values)+.05))
        # Estados de erro e linhas alternadas também precisam ser legíveis.
        ratios += [contrast(palette[text], palette[back]) for text in ("ForegroundNormal", "ForegroundNegative")
                   for back in ("BackgroundNormal", "BackgroundAlternate")]
    assert min(ratios) >= (7 if name.endswith("Contraste") else 4.5), (name, min(ratios))
    print(name, "menor contraste nominal", round(min(ratios), 2))

# Os arquivos versionados precisam bater com tokens.json; uma cópia alterada precisa falhar.
generator = here / "theme/generate.py"


def check(*args):
    return subprocess.run([sys.executable, "-I", "-B", str(generator), "--check", *args],
                          capture_output=True, text=True, timeout=30)


result = check()
assert result.returncode == 0, result.stdout + result.stderr
with tempfile.TemporaryDirectory() as folder:
    copy = Path(folder) / "overlay"
    shutil.copytree(overlay, copy)
    assert check("--root", str(copy)).returncode == 0
    target = copy / "usr/share/color-schemes/CEZBYTE.colors"
    target.write_text(target.read_text() + "divergente\n")
    assert check("--root", str(copy)).returncode == 1
    target.unlink()
    assert check("--root", str(copy)).returncode == 1

tokens = json.loads((here / "theme/tokens.json").read_text(encoding="utf-8"))
style = json.loads((overlay / "usr/share/zyos/style.json").read_text(encoding="utf-8"))
for group in ("colors", "opacity", "smoke", "blur", "radius", "spacing", "font", "motion"):
    assert style[group] == tokens[group], group


def channels(value):
    return ",".join(str(int(value[i:i + 2], 16)) for i in (1, 3, 5))


def over(front, back, alpha):
    pairs = zip(front.split(","), back.split(","))
    return ",".join(str(round(alpha * int(f) + (1 - alpha) * int(b))) for f, b in pairs)


colors, opacity = tokens["colors"], tokens["opacity"]
# Fundos possíveis atrás do vidro: branco, preto e amarelo da marca.
behind = [channels(c) for c in ("#FFFFFF", "#000000", colors["accent"])]
# O tema pede ao KWin para escurecer o fundo antes do desfoque (ContrastEffect).
plasmarc = configparser.ConfigParser()
plasmarc.read(overlay / "usr/share/plasma/desktoptheme/cezbyte/plasmarc")
smoke = tokens["smoke"]
assert plasmarc["ContrastEffect"]["enabled"] == "true"
# O KWin não carrega o contraste por conta própria; sem ele a fumaça não existe.
kwinrc = configparser.ConfigParser()
kwinrc.read(overlay / "etc/skel/.config/kwinrc")
assert kwinrc["Plugins"]["contrastEnabled"] == kwinrc["Plugins"]["blurEnabled"] == "true"
assert float(plasmarc["ContrastEffect"]["intensity"]) == smoke["intensity"] and smoke["contrast"] == 1
smoked = [over(back, "0,0,0", smoke["intensity"]) for back in behind]
failures = []
for surface, color, alpha, backs in [("barra e central", colors["glass"], opacity["liquid"], smoked),
                                     ("popover", colors["glass"], opacity["acrylic"], smoked),
                                     ("dica", colors["raised"], opacity["tip"], smoked),
                                     ("janela de vidro", colors["glass"], opacity["window"], smoked),
                                     ("menu de contexto", colors["window"], opacity["menu"], behind),
                                     ("terminal", colors["base"], opacity["terminal"], behind)]:
    composed = [over(channels(color), back, alpha) for back in backs]
    for role, minimum in [("text", 4.5), ("textSecondary", 4.5), ("accent", 3)]:
        ratio = min(contrast(channels(colors[role]), back) for back in composed)
        print(f"{surface} · {role}: {ratio:.2f} (mínimo {minimum})")
        if ratio < minimum:
            failures.append(f"{surface}/{role} {ratio:.2f} < {minimum}")

# A barra de título não recebe fumaça, então só leva texto primário, também sem foco.
for color in ("glass", "window"):
    ratio = min(contrast(channels(colors["text"]), over(channels(colors[color]), back, opacity["window"])) for back in behind)
    print(f"barra de título · {color}: {ratio:.2f} (mínimo 4.5)")
    if ratio < 4.5:
        failures.append(f"barra de título/{color} {ratio:.2f} < 4.5")

konsole = configparser.ConfigParser()
konsole.read(overlay / "usr/share/konsole/CEZBYTE.colorscheme")
assert float(konsole["General"]["Opacity"]) == opacity["terminal"]
background = konsole["Background"]["Color"]
# Exceções: preto e preto intenso (Color0) são a cor de fundo/atenuada do terminal.
ansi = {f"Color{i}{suffix}": konsole[f"Color{i}{suffix}"]["Color"]
        for i in range(8) for suffix in ("", "Intense")}
assert len(ansi) == 16
for label, back in [("sólido", background)] + [
        ("composto", over(background, b, opacity["terminal"])) for b in behind]:
    for key, value in ansi.items():
        if not key.startswith("Color0") and contrast(value, back) < 4.5:
            failures.append(f"ANSI {key} sobre {label} {contrast(value, back):.2f} < 4.5")
print("ANSI menor contraste sobre o terminal sólido",
      round(min(contrast(v, background) for k, v in ansi.items() if not k.startswith("Color0")), 2),
      "· preto/preto intenso (exceções)",
      " / ".join(f"{contrast(ansi[k], background):.2f}" for k in ("Color0", "Color0Intense")))
assert not failures, "contraste insuficiente: " + "; ".join(failures)
print("OK · janelas, ações, primeira sessão e contraste")

# Layout e plasmoides próprios: mesma lista de favoritos, módulos existentes e pacotes completos.
plasmoids = overlay / "usr/share/plasma/plasmoids"
layout = next((overlay / "usr/share/plasma/look-and-feel").rglob("org.kde.plasma.desktop-layout.js")).read_text()
listed = json.loads(re.search(r"(?m)^var favorites = (\[.*\]);$", layout)[1])
schema = (plasmoids / "org.cezbyte.launcher/contents/config/main.xml").read_text()
assert re.search(r'name="favorites".*?<default>(.*?)</default>', schema, re.S)[1].split(",") == listed
for name in re.findall(r'addWidget\("(org\.cezbyte\.\w+)"\)', layout):
    package = plasmoids / name
    assert json.loads((package / "metadata.json").read_text())["KPlugin"]["Id"] == name
    ui = package / "contents/ui"
    local = {path.stem for path in ui.glob("*.qml")}
    for path in ui.glob("*.qml"):
        text = path.read_text()
        assert set(re.findall(r'"(\w+)\.qml"', text)) <= local, path
        # Duração fixa ignoraria "Reduzir movimento".
        assert not re.search(r"duration:\s*\d", text), path
assert {"org.cezbyte.launcher", "org.cezbyte.controlcenter"} <= set(re.findall(r'addWidget\("([\w.]+)"\)', layout))

# Personalização: cada controle chama a interface real e avisa quando o sistema recusa.
person = desk["Personalize"].__init__.__globals__
person["WALL"] = str(wall)
with patch.dict(person, {"output": lambda *args: calls.append(args) or ""}):
    calls = []
    window = desk["Personalize"]()
    assert len(window.findChildren(desk["QToolButton"])) == 8
    for control in window.findChildren(desk["QToolButton"]) + window.findChildren(desk["QCheckBox"]):
        assert control.accessibleName()
        before = len(calls)
        control.click()
        assert len(calls) > before, control.accessibleName()
    for control in window.findChildren(desk["QComboBox"]):
        before = len(calls)
        control.activated.emit(1)
        assert len(calls) > before, control.accessibleName()
with patch.dict(person, {"output": lambda *args: None}), patch.object(desk["QMessageBox"], "warning") as warning:
    window = desk["Personalize"]()
    window.findChildren(desk["QToolButton"])[0].click()
    assert warning.call_count == 1

# Ícones derivados: "folder-new" é do Breeze e "folder" continua sendo nosso.
with tempfile.TemporaryDirectory() as folder:
    root = Path(folder)
    shutil.copytree(overlay / "usr/share/icons/cezbyte", root / "cezbyte")
    base = root / "breeze-dark/actions/22"
    base.mkdir(parents=True)
    for name in ("folder-new", "folder", "edit-copy"):
        (base / f"{name}.svg").write_text("<svg/>")
    (root / "breeze-dark/index.theme").write_text(
        "[Icon Theme]\nName=B\nDirectories=actions/22\n\n[actions/22]\nSize=22\nType=Fixed\n")
    command = [sys.executable, "-I", str(overlay / "usr/local/lib/zyos/icons"), folder]
    subprocess.run(command, check=True, stdout=subprocess.DEVNULL)
    first = (root / "cezbyte/index.theme").read_text()
    subprocess.run(command, check=True, stdout=subprocess.DEVNULL)
    assert (root / "cezbyte/index.theme").read_text() == first
    links = {path.name for path in (root / "cezbyte/breeze").rglob("*.svg")}
    assert links == {"folder-new.svg"}
    assert (root / "cezbyte/breeze/any/folder-new.svg").resolve() == (base / "folder-new.svg").resolve()

# Instalador: o estilo escuro não pode esconder o quadrado de marcar nem deixar
# a seleção invisível.
from PySide6.QtWidgets import QCheckBox, QRadioButton
installer = here.parent / "linux/calamares"
# O Calamares só lê a apresentação durante a cópia: um erro aqui passaria pelo build.
slides = re.sub(r'/\*.*?\*/|//[^\n]*|"[^"\n]*"', "", (installer / "show.qml").read_text(), flags=re.S)
assert slides.count("{") == slides.count("}"), "show.qml tem chaves desequilibradas"
sheet = re.sub(r"@(\w+)@", lambda found: colors[found[1]], (installer / "stylesheet.qss").read_text(encoding="utf-8"))
sheet = sheet.replace("/etc/calamares/branding/debian/", f"{installer}/")
for kind in (QCheckBox, QRadioButton):
    box = kind("Criptografar sistema")
    box.setAutoExclusive(False)
    box.setStyleSheet(sheet)
    box.resize(box.sizeHint())
    shades = []
    for state in (False, True):
        box.setChecked(state)
        image = box.grab().toImage()
        shades.append({image.pixelColor(x, y).name().upper() for x in range(18) for y in range(image.height())})
    assert colors["textSecondary"].upper() in shades[0], kind.__name__
    assert colors["accent"].upper() in shades[1], kind.__name__
print("OK · shell, personalização, ícones e instalador")
