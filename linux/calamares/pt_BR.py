"""Corrige o catálogo completo do Calamares da Debian sem trocar o executável."""
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

from PySide6.QtCore import QTranslator


MESSAGES = {
    "Keyboard model has been set to %1.": (
        "@label, %1 is keyboard model, as in Apple Magic Keyboard",
        "O modelo do teclado foi definido como %1.",
    ),
    "Set timezone to %1.": ("@action", "Definir o fuso horário como %1."),
}


def compile_catalog(source, output):
    tree = ET.parse(source)
    for text, (comment, replacement) in MESSAGES.items():
        matches = [
            msg for msg in tree.findall("./context[name='Config']/message")
            if msg.findtext("source") == text and msg.findtext("comment") == comment
        ]
        if len(matches) != 1:
            raise ValueError(f"Revisar o catálogo pt_BR do Calamares para {text!r}")
        translation = matches[0].find("translation")
        if "%1" not in (translation.text or ""):
            translation.text = replacement
            translation.attrib.pop("type", None)
    tree.write(source, encoding="utf-8", xml_declaration=True)
    output.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["/usr/lib/qt6/bin/lrelease", source, "-qm", output], check=True)
    # O catálogo em disco tem prioridade sobre TODOS os textos embutidos.
    # Conferir com Qt 6 tanto as duas substituições quanto uma entrada original.
    catalog = QTranslator()
    if not catalog.load(str(output)):
        raise RuntimeError("O Qt não carregou o catálogo do instalador")
    for text, (comment, _) in MESSAGES.items():
        translated = catalog.translate("Config", text, comment)
        if translated.count("%1") != 1 or translated == text:
            raise ValueError(f"Marcador inválido em {translated!r}")
    if not catalog.translate("Config", "Installation Complete", "@title"):
        raise ValueError("Catálogo pt_BR incompleto")


if __name__ == "__main__":
    compile_catalog(Path(sys.argv[1]), Path(sys.argv[2]))
