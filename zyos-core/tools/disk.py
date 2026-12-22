"""Cria uma imagem ZyFS nova. Não abre discos ou imagens existentes para escrita."""
import argparse, struct, zlib
from pathlib import Path
p=argparse.ArgumentParser()
p.add_argument('image',type=Path)
p.add_argument('--exe',type=Path,help='PE de console de até 4096 bytes')
p.add_argument('--sources',type=Path,help='Catálogo ASCII para fontes.txt')
p.add_argument('--wallpaper',type=Path,help='Papel de parede pessoal PNG, JPG ou WebP')
p.add_argument('--base',type=Path,help='Copiar os dados de uma imagem ZyFS ao importar uma foto')
args=p.parse_args()
if args.base and (not args.wallpaper or args.exe or args.sources):
    p.error("--base é exclusivo para importação com --wallpaper")
if args.image.exists():
    p.error("O destino já existe. Escolha um arquivo novo.")
def header(g,c):
    raw=struct.pack('<III',0x3153595a,g,c)
    return raw+struct.pack('<I',zlib.crc32(raw))
data=bytearray(1048576)
data[:16]=header(0x5a594f53,2048)
files=[(b'notas.txt',b'',0)]
for path,name in ((args.exe,b'externo.exe'),(args.sources,b'fontes.txt')):
    if path is None:
        continue
    if not path.is_file() or not 0<path.stat().st_size<=4096:
        p.error("Tamanho inválido")
    body=path.read_bytes()
    if name==b'fontes.txt' and (len(body)>4095 or any(c!=10 and not 32<=c<=126 for c in body)):
        p.error("Catálogo inválido")
    files.append((name,body,len(body) if name==b'externo.exe' else 0))
if len(files)>1:
    payload=struct.pack('<II',len(files),1)+b''.join(struct.pack('<20sI4096s',name,n,body) for name,body,n in files)
    payload=payload.ljust(8+12*4120,b'\0')
    data[512:528]=header(1,zlib.crc32(payload))
    data[1024:1024+len(payload)]=payload
if args.image.suffix!='.img':
    p.error("Escolha um novo arquivo com extensão .img")
if args.wallpaper:
    try:
        from wallpaper import clone, attach
        if args.base:
            data=clone(args.base)
        attach(data,args.wallpaper)
    except (OSError,ValueError,ImportError) as exc:
        p.error(str(exc))
with args.image.open('xb') as f:
    f.write(data)
