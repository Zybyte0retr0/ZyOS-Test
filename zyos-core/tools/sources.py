"""Cria um disco ZyFS separado com metadados públicos. Não instala pacotes."""
import argparse
from datetime import datetime
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from urllib.request import urlopen

ALLOWED = ('blackarch', 'blackarch-guide', 'namcap', 'blackarch-keyring')
ROOT = Path(__file__).resolve().parents[1]

def catalog(records):
    lines = ['BlackArch  /  Repositorios publicos', 'Dados do GitHub. Sem pacotes instalados.']
    for name in ALLOWED:
        slug = 'BlackArch/' + name
        url = 'https://github.com/' + slug
        repo = next((r for r in records if r['full_name'] == slug and
                     r['owner']['login'] == 'BlackArch' and r['html_url'] == url), None)
        if not repo:
            raise ValueError('Fonte ausente ou divergente: ' + slug)
        stamp = datetime.strptime(repo['pushed_at'], '%Y-%m-%dT%H:%M:%SZ')
        lines.extend(['', url, 'Ultimo envio em UTC: '+str(stamp)])
    return '\n'.join(lines)+'\n'

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('image',type=Path)
    args = parser.parse_args()
    if args.image.suffix != '.img' or args.image.exists():
        parser.error("Escolha um caminho novo com extensão .img")
    url='https://api.github.com/orgs/BlackArch/repos?per_page=100'
    with urlopen(url, timeout=20) as response:
        if response.url != url:
            parser.error("Origem divergente")
        data=catalog(json.loads(response.read(2_000_000)))
    with tempfile.TemporaryDirectory() as tmp:
        file=Path(tmp)/'fontes.txt'
        file.write_bytes(data.encode('ascii'))
        cmd=[sys.executable, ROOT/'tools/disk.py',args.image.absolute(),'--sources',file]
        for exe in (ROOT/'build/ola.exe', ROOT/'examples/ola.exe'):
            if exe.is_file():
                cmd.extend(['--exe',exe])
                break
        subprocess.run(cmd,check=True)
    print(data)

if __name__=='__main__':
    main()
