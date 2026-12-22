"""Converte os tokens dos cinco perfis em dados locais da interface."""
import json
from pathlib import Path

themes = json.loads(Path("assets/themes.json").read_text())
if len(themes)!=5:
    raise ValueError("Defina os cinco perfis")
print("static const Palette defaults[5]={")
for t in themes:
    vals=[int(t[k].removeprefix('#'),16) for k in ('primary','secondary','background')]
    if max(vals)>0xffffff or min(vals)<0 or not 0<=t['glass']<=60:
        raise ValueError(t['name'])
    print("{%d,%d,%d,%d}," % (*vals,t['glass']))
print("};")
print("static const char theme_names[][16]={"+','.join(json.dumps(t["name"],ensure_ascii=False) for t in themes)+"};")
