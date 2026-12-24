#!/usr/bin/env python3
"""Gera o tema CEZBYTE a partir de desktop/theme/tokens.json (só biblioteca padrão).

    python3 desktop/theme/generate.py            regenera os arquivos
    python3 desktop/theme/generate.py --check    sai com 1 se algo divergir ou faltar
    --root DIR   usa DIR no lugar de desktop/overlay (saída em DIR/usr/share)

Não edite os arquivos gerados: altere tokens.json ou este script.
"""
import argparse
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import icons  # noqa: E402  (com -I o Python não inclui a pasta do script)

TOKENS = json.loads((HERE / "tokens.json").read_text(encoding="utf-8"))
COLORS = TOKENS["colors"]
THEME = "usr/share/plasma/desktoptheme/cezbyte"
STYLE_KEYS = ("colors", "opacity", "smoke", "blur", "radius", "spacing", "font", "motion")
CONTRAST = {"black": "#000000", "surface": "#0A0A0A", "raised": "#1C1C1C", "secondary": "#E4E4E7"}


def rgb(value):
    return ",".join(str(int(value[i:i + 2], 16)) for i in (1, 3, 5))


def rgba(value, alpha):
    return rgb(value) if alpha >= 1 else f"{rgb(value)},{round(alpha * 255)}"


def blend(front, back, amount):
    f, b = ([int(v[i:i + 2], 16) for i in (1, 3, 5)] for v in (front, back))
    return "#" + "".join(f"{round(x * amount + y * (1 - amount)):02X}" for x, y in zip(f, b))


def ini(sections):
    out = []
    for name, entries in sections:
        out.append(f"[{name}]")
        out.extend(f"{key}={value}" for key, value in entries)
        out.append("")
    return "\n".join(out)


# --- Esquema de cores -----------------------------------------------------

def color_scheme(high=False):
    c, title = COLORS, "CEZBYTE"
    if high:
        # Alto contraste: superfícies pretas, texto secundário quase branco e bordas claras.
        c = dict(COLORS, base=CONTRAST["black"], window=CONTRAST["black"], glass=CONTRAST["surface"],
                 raised=CONTRAST["raised"], border="#FFFFFF", text="#FFFFFF",
                 textSecondary=CONTRAST["secondary"], dangerText="#FFB3B9", accentStrong=COLORS["accentSoft"])
        title = "CEZBYTE Alto Contraste"

    # Transparência só no cabeçalho: vira vidro na barra de título e nas janelas do estilo ZyOS.
    window = 1 if high else TOKENS["opacity"]["window"]

    def group(background, alternate, alpha=1):
        return [("BackgroundNormal", rgba(background, alpha)), ("BackgroundAlternate", rgb(alternate)),
                ("ForegroundNormal", rgb(c["text"])), ("ForegroundInactive", rgb(c["textSecondary"])),
                ("ForegroundActive", rgb(c["accent"])), ("ForegroundLink", rgb(c["link"])),
                ("ForegroundVisited", rgb(c["accentStrong"])), ("ForegroundNegative", rgb(c["dangerText"])),
                ("ForegroundNeutral", rgb(c["warning"])), ("ForegroundPositive", rgb(c["success"])),
                ("DecorationFocus", rgb(c["accent"])), ("DecorationHover", rgb(c["accentStrong"]))]

    selection = [("BackgroundNormal", rgb(c["accent"])), ("BackgroundAlternate", rgb(c["accentStrong"]))]
    selection += [(f"Foreground{kind}", rgb(c["onAccent"])) for kind in
                  ("Normal", "Inactive", "Active", "Link", "Visited", "Negative", "Neutral", "Positive")]
    selection += [("DecorationFocus", rgb(c["accent"])), ("DecorationHover", rgb(c["accentStrong"]))]

    # Efeitos de estado com os mesmos valores que o Breeze Dark distribui.
    sections = [
        ("ColorEffects:Disabled", [("Color", "56,56,56"), ("ColorAmount", 0), ("ColorEffect", 0),
                                   ("ContrastAmount", 0.65), ("ContrastEffect", 1),
                                   ("IntensityAmount", 0.1), ("IntensityEffect", 2)]),
        ("ColorEffects:Inactive", [("ChangeSelectionColor", "true"), ("Color", "112,111,110"),
                                   ("ColorAmount", 0.025), ("ColorEffect", 2), ("ContrastAmount", 0.1),
                                   ("ContrastEffect", 2), ("Enable", "false"), ("IntensityAmount", 0),
                                   ("IntensityEffect", 0)]),
        ("Colors:Button", group(c["raised"], c["glass"])),
        ("Colors:Complementary", group(c["glass"], c["raised"])),
        ("Colors:Header", group(c["glass"], c["window"], window)),
        ("Colors:Header][Inactive", group(c["window"], c["glass"], window)),
        ("Colors:Selection", selection),
        ("Colors:Tooltip", group(c["raised"], c["glass"])),
        ("Colors:View", group(c["base"], c["window"])),
        ("Colors:Window", group(c["window"], c["glass"])),
        ("General", [("ColorScheme", title.replace(" ", "")), ("Name", title), ("shadeSortColumn", "true")]),
        ("KDE", [("contrast", 8 if high else 4)]),
        ("WM", [("activeBackground", rgb(c["glass"])), ("activeForeground", rgb(c["text"])),
                ("activeBlend", rgb(c["accent"])), ("inactiveBackground", rgb(c["window"])),
                ("inactiveForeground", rgb(c["textSecondary"])), ("inactiveBlend", rgb(c["border"]))]),
    ]
    return ini(sections)


# --- Konsole --------------------------------------------------------------

def konsole_colors():
    c, ansi = COLORS, TOKENS["ansi"]
    sections = []

    def add(name, color):
        sections.append((name, [("Color", rgb(color))]))

    add("Background", c["base"])
    add("BackgroundFaint", c["base"])
    add("BackgroundIntense", c["window"])
    for i in range(8):
        add(f"Color{i}", ansi["normal"][i])
        add(f"Color{i}Faint", blend(ansi["normal"][i], c["base"], 0.7))
        add(f"Color{i}Intense", ansi["intense"][i])
    add("Foreground", c["text"])
    add("ForegroundFaint", c["textSecondary"])
    add("ForegroundIntense", c["reflection"])
    sections.append(("General", [("Blur", "true"), ("Description", "CEZBYTE"),
                                 ("Opacity", TOKENS["opacity"]["terminal"]), ("Wallpaper", "")]))
    return ini(sections)


def konsole_profile():
    font = TOKENS["font"]
    return ini([
        ("Appearance", [("ColorScheme", "CEZBYTE"),
                        ("Font", f"{font['mono']},{font['size']},-1,5,400,0,0,0,0,0,0,0,0,0,0,1")]),
        ("Cursor Options", [("CustomCursorColor", rgb(COLORS["accent"])),
                            ("CustomCursorTextColor", rgb(COLORS["onAccent"])),
                            ("UseCustomCursorColor", "true")]),
        ("General", [("Name", "CEZBYTE"), ("Parent", "FALLBACK/")]),
        ("Scrolling", [("HistorySize", 10000)]),
    ])


# --- SVG do tema Plasma ---------------------------------------------------

CORNERS = ("topleft", "topright", "bottomleft", "bottomright")


def num(value):
    return f"{value:g}"


class Svg:
    """Cada elemento com id é um grupo com caixa própria; o KSvg desenha um id por vez."""

    def __init__(self):
        self.defs, self.body, self.x, self.y, self.row = [], [], 0, 0, 0

    def element(self, ident, width, height, shapes=()):
        if self.x + width > 600:
            self.x, self.y, self.row = 0, self.y + self.row + 4, 0
        inner = f'<rect width="{num(width)}" height="{num(height)}" fill="#000000" fill-opacity="0"/>'
        self.body.append(f'<g id="{ident}" transform="translate({num(self.x)},{num(self.y)})">'
                         f'{inner}{"".join(shapes)}</g>')
        self.x += width + 4
        self.row = max(self.row, height)

    def text(self):
        height = self.y + self.row + 4
        defs = f"<defs>{''.join(self.defs)}</defs>" if self.defs else ""
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="640" height="{num(height)}" '
                f'viewBox="0 0 640 {num(height)}">\n{defs}\n' + "\n".join(self.body) + "\n</svg>\n")


def rect(x, y, w, h, color, alpha=1):
    return (f'<rect x="{num(x)}" y="{num(y)}" width="{num(w)}" height="{num(h)}" '
            f'fill="{color}" fill-opacity="{num(alpha)}"/>')


def path(d, color, alpha=1):
    return f'<path d="{d}" fill="{color}" fill-opacity="{num(alpha)}"/>'


def flip(corner, width, height, shape):
    """Desenha o canto superior esquerdo espelhado para o canto pedido."""
    sx, tx = (-1, width) if corner.endswith("right") else (1, 0)
    sy, ty = (-1, height) if corner.startswith("bottom") else (1, 0)
    return f'<g transform="matrix({sx},0,0,{sy},{num(tx)},{num(ty)})">{shape}</g>'


def rounded(w, h, r):
    return f"M0 {num(r)}A{num(r)} {num(r)} 0 0 1 {num(r)} 0H{num(w)}V{num(h)}H0Z"


def arc_line(r):
    i = r - 1
    return (f"M0 {num(r)}A{num(r)} {num(r)} 0 0 1 {num(r)} 0V1"
            f"A{num(i)} {num(i)} 0 0 0 1 {num(r)}Z")


def surface(svg, prefix, radius, color, alpha, mid=32, glass=False):
    """Fundo de nove partes: preenchimento, borda, linha de luz e, no vidro, brilho no topo.

    O brilho é um gradiente que termina dentro da faixa superior, então as nove
    partes continuam se encaixando em qualquer tamanho. Não há refração.
    """
    r = radius
    edge = (COLORS["reflection"], TOKENS["opacity"]["edge"])
    mirror = (COLORS["reflection"], TOKENS["opacity"]["rim"])
    sheen, shine = "sheen" + prefix, "shine" + prefix
    svg.defs.append(f'<linearGradient id="{shine}" gradientUnits="userSpaceOnUse" x1="0" y1="1" x2="0" '
                    f'y2="{num(r)}"><stop offset="0" stop-color="{mirror[0]}" stop-opacity="{num(mirror[1])}"/>'
                    f'<stop offset="1" stop-color="{mirror[0]}" stop-opacity="0"/></linearGradient>')
    if glass:
        svg.defs.append(f'<linearGradient id="{sheen}" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="0" '
                        f'y2="{num(r)}"><stop offset="0" stop-color="{COLORS["reflection"]}" '
                        f'stop-opacity="{num(TOKENS["opacity"]["sheen"])}"/><stop offset="1" '
                        f'stop-color="{COLORS["reflection"]}" stop-opacity="0"/></linearGradient>')
    for corner in CORNERS:
        shapes = [path(rounded(r, r, r), color, alpha), path(arc_line(r), *edge)]
        if corner.startswith("top"):
            i = r - 1
            if glass:
                shapes.insert(1, f'<path d="{rounded(r, r, r)}" fill="url(#{sheen})"/>')
            # A luz se apaga ao descer a curva, sem degrau onde o canto termina.
            shapes.append(f'<path d="M1 {num(r)}A{num(i)} {num(i)} 0 0 1 {num(r)} 1V2'
                          f'A{num(r - 2)} {num(r - 2)} 0 0 0 2 {num(r)}Z" fill="url(#{shine})"/>')
        svg.element(prefix + corner, r, r, [flip(corner, r, r, "".join(shapes))])
    light = [f'<rect width="{num(mid)}" height="{num(r)}" fill="url(#{sheen})"/>'] if glass else []
    svg.element(prefix + "top", mid, r, [rect(0, 0, mid, r, color, alpha), *light,
                                         rect(0, 0, mid, 1, *edge), rect(0, 1, mid, 1, *mirror)])
    svg.element(prefix + "bottom", mid, r, [rect(0, 0, mid, r, color, alpha),
                                            rect(0, r - 1, mid, 1, *edge)])
    svg.element(prefix + "left", r, mid, [rect(0, 0, r, mid, color, alpha), rect(0, 0, 1, mid, *edge)])
    svg.element(prefix + "right", r, mid, [rect(0, 0, r, mid, color, alpha),
                                           rect(r - 1, 0, 1, mid, *edge)])
    svg.element(prefix + "center", mid, mid, [rect(0, 0, mid, mid, color, alpha)])


def mask(svg, radius, mid=32):
    r, black = radius, "#000000"
    for corner in CORNERS:
        svg.element("mask-" + corner, r, r, [flip(corner, r, r, path(rounded(r, r, r), black))])
    for name, w, h in (("top", mid, r), ("bottom", mid, r), ("left", r, mid),
                       ("right", r, mid), ("center", mid, mid)):
        svg.element("mask-" + name, w, h, [rect(0, 0, w, h, black)])


def shadow(svg, radius, mid=32):
    size, strength = TOKENS["shadow"]["size"], TOKENS["shadow"]["opacity"]
    r, total = radius, radius + size
    # Queda quadrática: (distância relativa, fração da opacidade máxima).
    fall = [(0, 1), (0.25, 0.56), (0.5, 0.25), (0.75, 0.06), (1, 0)]

    def stops(pairs):
        return "".join(f'<stop offset="{num(round(o, 4))}" stop-color="#000000" '
                       f'stop-opacity="{num(round(a, 4))}"/>' for o, a in pairs)

    def linear(ident, x1, y1, x2, y2):
        svg.defs.append(f'<linearGradient id="{ident}" gradientUnits="userSpaceOnUse" x1="{num(x1)}" '
                        f'y1="{num(y1)}" x2="{num(x2)}" y2="{num(y2)}">'
                        f'{stops([(o, strength * a) for o, a in fall])}</linearGradient>')

    corner_stops = [(0, 0), ((r - 0.5) / total, 0)]
    corner_stops += [((r + o * size) / total, strength * a) for o, a in fall]
    svg.defs.append(f'<radialGradient id="shadow-corner" gradientUnits="userSpaceOnUse" cx="{total}" '
                    f'cy="{total}" r="{total}">{stops(corner_stops)}</radialGradient>')
    linear("shadow-to-top", 0, size, 0, 0)
    linear("shadow-to-bottom", 0, 0, 0, size)
    linear("shadow-to-left", size, 0, 0, 0)
    linear("shadow-to-right", 0, 0, size, 0)

    def fill(w, h, ident):
        return f'<rect width="{num(w)}" height="{num(h)}" fill="url(#{ident})"/>'

    for corner in CORNERS:
        svg.element("shadow-" + corner, total, total,
                    [flip(corner, total, total, fill(total, total, "shadow-corner"))])
    for side, w, h in (("top", mid, size), ("bottom", mid, size), ("left", size, mid),
                       ("right", size, mid)):
        svg.element("shadow-" + side, w, h, [fill(w, h, "shadow-to-" + side)])
    for side in ("top", "bottom", "left", "right"):
        svg.element(f"shadow-hint-{side}-margin", size, size)


def margins(svg, prefix, horizontal, vertical):
    for side, value in (("top", vertical), ("bottom", vertical),
                        ("left", horizontal), ("right", horizontal)):
        svg.element(f"{prefix}hint-{side}-margin", value, value)


def background(radius, alpha, margin, thick=None, color="glass", glass=True):
    svg = Svg()
    surface(svg, "", radius, COLORS[color], alpha, glass=glass)
    mask(svg, radius)
    shadow(svg, radius)
    margins(svg, "", margin, margin)
    if thick:
        margins(svg, "thick-", thick, thick)
        svg.element("thick-center", 32, 32)
    return svg.text()


def task_frame(svg, prefix, border, fill, mark, edge):
    """Quadro de tarefa. `border` define a largura da marca: quanto maior, mais curta."""
    radius, deep = 6, 8
    horizontal = edge in ("bottom", "top")
    side_w, side_h = (border, deep) if horizontal else (deep, border)
    color, alpha = fill
    for corner in CORNERS:
        shape = path(rounded(side_w, side_h, radius), color, alpha)
        svg.element(prefix + corner, side_w, side_h, [flip(corner, side_w, side_h, shape)])
    for name, w, h in (("top", 16, side_h), ("bottom", 16, side_h), ("left", side_w, 16),
                       ("right", side_w, 16), ("center", 16, 16)):
        shapes = [rect(0, 0, w, h, color, alpha)]
        if mark and name == edge:
            tone, strength = mark
            x, y, mw, mh = {"bottom": (0, h - 3, w, 3), "top": (0, 0, w, 3),
                            "left": (0, 0, 3, h), "right": (w - 3, 0, 3, h)}[name]
            shapes.append(rect(x, y, mw, mh, tone, strength))
        svg.element(prefix + name, w, h, shapes)
    margins(svg, prefix, 4, 4)


def tasks():
    c, svg = COLORS, Svg()
    white = c["reflection"]
    none = ("#000000", 0)
    states = {
        # nome: (fundo, fundo sob o ponteiro, marca, largura da borda)
        "normal": (none, (white, 0.10), (c["textSecondary"], 1), 19),
        "focus": ((white, 0.10), (white, 0.15), (c["accent"], 1), 15),
        "minimized": (none, (white, 0.10), (c["outline"], 1), 21),
        "attention": ((c["danger"], 0.28), (c["danger"], 0.40), (c["danger"], 1), 10),
    }
    for edge, direction in (("bottom", ""), ("top", "north-"), ("left", "west-"), ("right", "east-")):
        for name, (fill, hover, mark, border) in states.items():
            task_frame(svg, f"{direction}{name}-", border, fill, mark, edge)
            task_frame(svg, f"{direction}{name}-hover-", border, hover, mark, edge)
        task_frame(svg, f"{direction}hover-", 10, (white, 0.12), None, edge)
        task_frame(svg, f"{direction}launcher-hover-", 10, (white, 0.12), None, edge)
        task_frame(svg, f"{direction}progress-", 10, (c["success"], 0.28), None, edge)
    for side, d in (("top", "M3 8L8 3L13 8Z"), ("bottom", "M3 8L8 13L13 8Z"),
                    ("left", "M8 3L3 8L8 13Z"), ("right", "M8 3L13 8L8 13Z")):
        svg.element("group-expander-" + side, 16, 16, [path(d, c["text"])])
    return svg.text()


def plasma_theme():
    radius, opacity = TOKENS["radius"], TOKENS["opacity"]
    files = {
        "metadata.json": json.dumps({
            "KPlugin": {"Authors": [{"Name": "CEZBYTE"}], "Category": "Plasma Theme",
                        "Description": "Black Glass: vidro fumê e foco amarelo do ZyOS", "Id": "cezbyte",
                        "License": "GPL-3.0-or-later", "Name": "CEZBYTE", "Version": "2.0"},
            "X-Plasma-API": "5.0"}, ensure_ascii=False, indent=2) + "\n",
        "colors": color_scheme(),
        "plasmarc": ini([("AdaptiveTransparency", [("enabled", "true")]),
                         # Escurece o fundo antes do vidro: garante o texto sobre papel de parede claro.
                         ("ContrastEffect", [("enabled", "true"), *TOKENS["smoke"].items()]),
                         ("BlurBehindEffect", [("enabled", "true")])]),
        "widgets/tasks.svg": tasks(),
    }
    # Raiz: composição sem desfoque (opaca). translucent/: com desfoque.
    # solid/ e opaque/: painel sólido e sessão sem composição.
    for folder, blurred in (("", False), ("translucent/", True), ("solid/", False), ("opaque/", False)):
        liquid = opacity["liquid"] if blurred else opacity["glassSolid"]
        acrylic = opacity["acrylic"] if blurred else opacity["glassSolid"]
        files[folder + "widgets/panel-background.svg"] = background(radius["surface"], liquid, 4, thick=6)
        tip = opacity["tip"] if blurred else opacity["glassSolid"]
        files[folder + "dialogs/background.svg"] = background(radius["popup"], acrylic, 8)
        files[folder + "widgets/tooltip.svg"] = background(radius["control"], tip, 6, color="raised")
    return {f"{THEME}/{name}": text for name, text in files.items()}


def qml_tokens():
    """Medidas e tempos para os plasmoides. As cores vêm do tema Plasma, por Kirigami.Theme."""
    radius, spacing, motion = TOKENS["radius"], TOKENS["spacing"], TOKENS["motion"]
    values = [("int", "unit", spacing["unit"]), ("int", "grid", spacing["grid"]), ("int", "group", spacing["group"]),
              ("int", "control", radius["control"]), ("int", "card", radius["card"]),
              ("int", "popup", radius["popup"])]
    lines = [f"    readonly property {kind} {name}: {value}" for kind, name, value in values]
    lines.append("    // Acompanha a velocidade de animação do sistema: 0 desliga o movimento.")
    lines.append("    readonly property real pace: Kirigami.Units.longDuration / 200")
    lines += [f"    readonly property int {name}: Math.round({motion[name]} * pace)"
              for name in ("press", "hover", "enter", "exit")]
    lines.append(f'    readonly property color danger: "{COLORS["danger"]}"')
    return ("// Gerado por desktop/theme/generate.py. Altere tokens.json.\npragma Singleton\n\nimport QtQuick\n"
            "import org.kde.kirigami as Kirigami\n\nQtObject {\n" + "\n".join(lines) + "\n}\n")


GLASS_QML = """// Gerado por desktop/theme/generate.py. Lâmina de vidro: luz no topo e borda clara.
import QtQuick
import org.kde.kirigami as Kirigami

Rectangle {
    id: glass
    property real strength: 1
    property bool focused: false
    readonly property color light: Kirigami.Theme.textColor
    radius: Zy.card
    border.width: focused ? 2 : 1
    border.color: focused ? Kirigami.Theme.highlightColor : Qt.alpha(light, 0.14)
    gradient: Gradient {
        GradientStop { position: 0; color: Qt.alpha(glass.light, 0.11 * glass.strength) }
        GradientStop { position: 1; color: Qt.alpha(glass.light, 0.045 * glass.strength) }
    }
    Rectangle {
        // Reflexo de um pixel, só na parte reta da borda superior.
        visible: !glass.focused
        anchors { top: parent.top; left: parent.left; right: parent.right; leftMargin: glass.radius; rightMargin: glass.radius }
        height: 1
        gradient: Gradient {
            orientation: Gradient.Horizontal
            GradientStop { position: 0; color: "transparent" }
            GradientStop { position: 0.5; color: Qt.alpha(glass.light, 0.38) }
            GradientStop { position: 1; color: "transparent" }
        }
    }
}
"""


def outputs():
    style = {key: TOKENS[key] for key in STYLE_KEYS}
    result = {
        "usr/share/color-schemes/CEZBYTE.colors": color_scheme(),
        "usr/share/color-schemes/CEZBYTEAltoContraste.colors": color_scheme(high=True),
        "usr/share/konsole/CEZBYTE.colorscheme": konsole_colors(),
        "usr/share/konsole/CEZBYTE.profile": konsole_profile(),
        "usr/share/zyos/style.json": json.dumps(style, ensure_ascii=False, indent=2) + "\n",
    }
    for plasmoid in ("launcher", "controlcenter"):
        folder = f"usr/share/plasma/plasmoids/org.cezbyte.{plasmoid}/contents/ui"
        result[f"{folder}/Zy.qml"] = qml_tokens()
        result[f"{folder}/Glass.qml"] = GLASS_QML
        result[f"{folder}/qmldir"] = "singleton Zy 1.0 Zy.qml\nGlass 1.0 Glass.qml\n" + ("Signature 1.0 Signature.qml\n" if plasmoid == "launcher" else "")
    result.update(plasma_theme())
    result.update(icons.outputs())
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="apenas comparar")
    parser.add_argument("--root", type=Path, default=HERE.parent / "overlay")
    options = parser.parse_args()
    files = outputs()
    if options.check:
        wrong = [f"{'ausente' if not (options.root / name).is_file() else 'divergente'}: {name}"
                 for name, text in files.items()
                 if not (options.root / name).is_file()
                 or (options.root / name).read_bytes() != text.encode("utf-8")]
        wrong += [f"inesperado: {p.relative_to(options.root)}" for folder in (THEME, icons.ROOT)
                  for p in sorted((options.root / folder).rglob("*"))
                  if p.is_file() and str(p.relative_to(options.root)) not in files]
        if wrong:
            print("\n".join(wrong))
            return 1
        print(f"OK · {len(files)} arquivos do tema em dia")
        return 0
    for name, text in files.items():
        target = options.root / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(text.encode("utf-8"))
    print(f"{len(files)} arquivos gerados em {options.root}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
