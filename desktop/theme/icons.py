#!/usr/bin/env python3
"""Gera o tema de ícones CEZBYTE (só biblioteca padrão). Rode por desktop/theme/generate.py.

Desenhos originais em grade de 64: ladrilho com raio 15, traço de 4 e no máximo
uma cor de destaque. O que não está aqui vem do Breeze Dark.
"""
import json
from pathlib import Path

C = json.loads((Path(__file__).resolve().parent / "tokens.json").read_text(encoding="utf-8"))["colors"]
ROOT = "usr/share/icons/cezbyte"
Y, W, K, R, G = C["accent"], C["text"], C["base"], C["danger"], C["textSecondary"]


def svg(body, defs=""):
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64">'
            f"<defs>{defs}</defs>{body}</svg>\n")


def gradient(name, top, bottom):
    return (f'<linearGradient id="{name}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{top}"/>'
            f'<stop offset="1" stop-color="{bottom}"/></linearGradient>')


def line(d, color=W, width=4):
    return (f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}" '
            'stroke-linecap="round" stroke-linejoin="round"/>')


def fill(d, color=W):
    return f'<path d="{d}" fill="{color}"/>'


def dot(x, y, r, color=W):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{color}"/>'


def tile(glyph, light=False):
    """Ladrilho de aplicativo: vidro escuro ou amarelo da marca."""
    top, bottom = (C["accentSoft"], C["accent"]) if light else ("#343A47", "#14171C")
    rim = "#FFF3B8" if light else C["outline"]
    return svg(f'<rect x="4" y="4" width="56" height="56" rx="15" fill="url(#t)"/>'
               f'<rect x="5" y="5" width="54" height="54" rx="14" fill="none" stroke="{rim}" stroke-width="2"/>'
               + glyph, gradient("t", top, bottom))


GEAR = ("M32 17v5M32 42v5M17 32h5M42 32h5M21.4 21.4l3.5 3.5M39.1 39.1l3.5 3.5"
        "M42.6 21.4l-3.5 3.5M24.9 39.1l-3.5 3.5")

APPS = {
    ("utilities-terminal", "org.kde.konsole", "konsole"): tile(line("M18 23l9 9-9 9", Y) + line("M32 42h14")),
    ("system-file-manager", "org.kde.dolphin", "dolphin"): tile(
        fill("M12 22a4 4 0 0 1 4-4h10l5 5h17a4 4 0 0 1 4 4v17a4 4 0 0 1-4 4H16a4 4 0 0 1-4-4z", K)
        + line("M20 38h24", Y), light=True),
    ("preferences-system", "systemsettings", "preferences-desktop"): tile(
        line(GEAR) + '<circle cx="32" cy="32" r="10" fill="none" stroke="%s" stroke-width="4"/>' % W
        + dot(32, 32, 3.5, Y)),
    ("zyos-control-center",): tile(line("M17 24h30M17 40h30", G) + dot(39, 24, 6, Y) + dot(25, 40, 6)),
    ("zyos-personalization",): tile(
        '<circle cx="32" cy="32" r="15" fill="none" stroke="%s" stroke-width="4"/>' % W
        + fill("M32 21a11 11 0 0 1 0 22z", Y)),
    ("preferences-desktop-notification", "preferences-desktop-notification-bell", "notifications"): tile(
        line("M20 41h24c-3-3-4-6-4-11a8 8 0 0 0-16 0c0 5-1 8-4 11zM29 47h6") + dot(43, 21, 5, Y)),
    ("applications-development", "zyos-developer"): tile(line("M24 22L14 32l10 10M40 22l10 10-10 10")
                                                         + line("M35 20l-6 24", Y)),
    ("kate", "accessories-text-editor"): tile(line("M18 46h28", G) + line("M22 38l2-7 15-15 5 5-15 15z")
                                              + line("M35 20l5 5", Y)),
    ("zyos-installer",): tile(line("M32 16v20M23 28l9 9 9-9", Y) + line("M17 40v5a3 3 0 0 0 3 3h24a3 3 0 0 0 3-3v-5")),
    ("system-search",): tile('<circle cx="29" cy="29" r="11" fill="none" stroke="%s" stroke-width="4"/>' % W
                                      + line("M38 38l9 9", Y)),
}

# Símbolo dentro de cada pasta, centrado em 32,38.
GLYPHS = {
    ("folder", "inode-directory", "folder-open"): "",
    ("folder-documents", "folder-document"): line("M25 32h14M25 38h14M25 44h8", K, 3),
    ("folder-download", "folder-downloads"): line("M32 30v14M26 39l6 6 6-6", K, 3),
    ("folder-pictures", "folder-image"): line("M23 45l6-8 5 5 3-3 5 6z", K, 3) + dot(38, 32, 2.5, K),
    ("folder-music", "folder-sound"): line("M28 43V31l10-2v12", K, 3) + dot(25.5, 43, 3, K) + dot(35.5, 41, 3, K),
    ("folder-videos", "folder-video"): fill("M27 30l12 8-12 8z", K),
    ("user-desktop", "folder-desktop"): line("M23 31h18v11H23zM29 47h6", K, 3),
    ("user-home", "folder-home"): line("M23 38l9-8 9 8M26 37v9h12v-9", K, 3),
    ("folder-templates",): line("M25 31h14v14H25zM25 36h14", K, 3),
    ("folder-publicshare", "folder-public"): dot(32, 33, 3.5, K) + line("M25 46c0-5 3-7 7-7s7 2 7 7", K, 3),
    ("folder-git", "folder-development", "folder-script"): line("M28 32l-6 6 6 6M36 32l6 6-6 6", K, 3),
    ("folder-remote", "folder-network", "network-workgroup"): (
        '<circle cx="32" cy="38" r="8" fill="none" stroke="%s" stroke-width="3"/>' % K + line("M24 38h16M32 30v16", K, 2)),
}


def folder(glyph):
    back = "M6 18a5 5 0 0 1 5-5h13a5 5 0 0 1 3.6 1.5L32 19h21a5 5 0 0 1 5 5v24H6z"
    front = "M6 26a4 4 0 0 1 4-4h44a4 4 0 0 1 4 4v22a5 5 0 0 1-5 5H11a5 5 0 0 1-5-5z"
    return svg(fill(back, "#B98A00") + f'<path d="{front}" fill="url(#f)"/>'
               + line("M10 23.2h44", "#FFF3B8", 1.4) + glyph, gradient("f", "#FFE066", "#FFC800"))


def trash(full):
    paper = line("M22 19l4-8 7 5 5-6 6 9", G, 3) if full else ""
    return svg(paper + '<path d="M14 20h36l-3.4 32a5 5 0 0 1-5 4.5H22.4a5 5 0 0 1-5-4.5z" fill="url(#b)"/>'
               + line("M12 20h40", W) + line("M26 30l1 16M38 30l-1 16M32 30v16", Y if full else G, 3),
               gradient("b", "#454C5B", "#20242C"))


def symbolic(glyph):
    """Versão de uma cor, recolorida pelo KDE conforme o texto em volta."""
    for color in (Y, W, K, R, G):
        glyph = glyph.replace(f'"{color}"', '"currentColor"')
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="10 10 44 44">'
            f'<style id="current-color-scheme" type="text/css">.ColorScheme-Text {{ color:{W}; }}</style>'
            f'<g class="ColorScheme-Text">{glyph}</g></svg>\n')


# O Breeze não oferece estes nomes; sem eles o ladrilho colorido apareceria na barra.
SYMBOLIC = {
    "utilities-terminal-symbolic": line("M14 18l14 14-14 14M34 46h16"),
    "folder-symbolic": line("M13 21a3 3 0 0 1 3-3h9l5 5h18a3 3 0 0 1 3 3v18a3 3 0 0 1-3 3H16a3 3 0 0 1-3-3z"),
    "system-shutdown-symbolic": line("M22 18a17 17 0 1 0 20 0M32 13v18"),
    "notifications-symbolic": line("M17 43h30c-4-4-5-7-5-13a10 10 0 0 0-20 0c0 6-1 9-5 13zM28 50h8"),
    "system-search-symbolic": '<circle cx="28" cy="28" r="13" fill="none" stroke="%s" stroke-width="4"/>' % W
                              + line("M38 38l12 12"),
    # Em 16 px, o Breeze aponta este nome para o ícone de VPN.
    "network-wired-symbolic": line("M14 15h36v24H14zM32 39v10M22 49h20"),
}
SYMBOLIC["search-symbolic"] = SYMBOLIC["system-search-symbolic"]


def outputs():
    files = {}
    groups = [("apps", APPS)]
    groups.append(("places", {**{names: folder(glyph) for names, glyph in GLYPHS.items()},
                              ("user-trash",): trash(False), ("user-trash-full",): trash(True)}))
    for context, icons in groups:
        for names, text in icons.items():
            for name in names:
                files[f"{ROOT}/{context}/scalable/{name}.svg"] = text
    for name, glyph in SYMBOLIC.items():
        files[f"{ROOT}/symbolic/scalable/{name}.svg"] = symbolic(glyph)
    sections = "".join(f"\n[{context}/scalable]\nSize=64\nMinSize=8\nMaxSize=512\nContext={title}\nType=Scalable\n"
                       for context, title in (("apps", "Applications"), ("places", "Places"), ("symbolic", "Actions")))
    files[f"{ROOT}/index.theme"] = ("[Icon Theme]\nName=CEZBYTE\nComment=Ícones Black Glass do ZyOS\n"
                                    "Inherits=breeze-dark,hicolor\nDirectories=apps/scalable,places/scalable,symbolic/scalable\n"
                                    "KDE-Extensions=.svg\n" + sections)
    return files
