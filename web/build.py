#!/usr/bin/env python3
"""Gera os dois pontos de entrada autônomos usando apenas a biblioteca padrão."""
import argparse
import base64
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
CORE = ROOT / 'zyos-core'
ASSETS = CORE / 'assets'


def read(file):
    return file.read_text(encoding='utf-8').rstrip()


def symbols():
    """Converte a faixa de ícones do Core em símbolos SVG independentes."""
    sheet = read(ASSETS / 'icons.svg')
    subset = re.split(r'<!--.*?-->', sheet)
    ids = ['term', 'notes', 'files', 'system', 'security', 'tools', 'code',
           'settings', 'web', 'power']
    if len(subset) != 1 + len(ids):
        raise ValueError('Verifique a ordem dos ícones do Core')
    definitions = [subset[0].split('<defs>')[1].split('</defs>')[0].strip()]
    for name, source in zip(ids, subset[1:]):
        content = re.sub(r'transform="translate\(\d+\)"', '', source.replace('</svg>', ''))
        definitions.append(f'<symbol id="i-{name}" viewBox="0 0 40 40" '
                           'stroke-linecap="round" stroke-linejoin="round">'
                           f'{content.strip()}</symbol>')
    return '\n'.join(definitions).replace('id="', 'id="core-').replace('url(#', 'url(#core-')


def data_uri(source):
    payload = base64.b64encode(source.read_bytes()).decode('ascii')
    return 'data:image/svg+xml;base64,' + payload


def generate():
    version = re.search(r'^#define VERSION "([\w.-]+)"', read(CORE / 'kernel/core.h'), re.M)
    if not version:
        raise ValueError('Versão ausente no Core')
    themes = json.loads(read(ASSETS / 'themes.json'))
    logo = read(ASSETS / 'boot-wordmark.svg').split('<g ')[1].split('</g>')[0]
    logo = '<g ' + logo.replace('fill="white"', 'fill="url(#boot-logo)"') + '</g>'
    parts = {
        'css': '\n'.join(read(HERE / f) for f in ('style.css', 'docs.css', 'apps.css')),
        'symbols': symbols(),
        'logo': logo,
        'example': data_uri(CORE / 'examples/horizonte.svg'),
        'version': version.group(1),
        'themes': json.dumps(themes, ensure_ascii=False).replace('<', r'\u003c'),
        'scripts': '\n'.join(read(HERE / f) for f in
                             ('art.js', 'shell.js', 'data.js', 'docs.js', 'apps.js'))
    }
    if '</script' in parts['scripts'].lower():
        raise ValueError('Sequência de fechamento de script nos fontes')
    html = re.sub(r'@@(\w+)@@', lambda m: parts[m[1]], read(HERE / 'shell.html'))
    return (html + '\n').encode('utf-8')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='confere o HTML oficial sem gravar')
    args = parser.parse_args()
    result = generate()
    official = ROOT / 'ZyOS.html'
    if args.check:
        if not official.is_file() or official.read_bytes() != result:
            raise SystemExit('HTML desatualizado. Execute python3 web/build.py')
        print('ZyOS.html corresponde aos fontes.')
        return
    for dest in (official, ROOT / 'dist/pages/index.html'):
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(result)
        print(dest.relative_to(ROOT), len(result), 'bytes')


if __name__ == '__main__':
    main()
