"""Confere recusas de empacotamento e limpeza só em uma pasta descartável."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
DRIVER = 'scripts/core-build.py'


def check(wd, message=None):
    result = subprocess.run([sys.executable, DRIVER, 'inspect'], cwd=wd,
                            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    if message is None:
        result.check_returncode()
    elif result.returncode == 0 or message not in result.stdout:
        raise RuntimeError(f'Esperada recusa por "{message}". Obtido {result.stdout}')
    else:
        print(f'Entrada rejeitada como esperado · {message}')


def exercise(wd):
    info = json.loads((ROOT / 'dist/build.json').read_text())
    version = subprocess.check_output([sys.executable, DRIVER, 'version'], cwd=ROOT, text=True).strip()
    if info['image'] != f'ZyOS-Core-{version}-x86_64.iso':
        raise RuntimeError('Nome de imagem inesperado.')
    files = ['Makefile.legacy', DRIVER, 'zyos-core/kernel/core.h', 'zyos-core/Makefile',
             'dist/' + info['image'], 'dist/build.json', 'dist/ElTorito.txt', 'dist/SHA256SUMS.txt']
    files += ['zyos-core/build/' + name for name in ('cd/bios.img', 'cd/efi.img', 'kernel.bin', 'BOOTX64.EFI')]
    for item in files:
        (wd / item).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / item, wd / item)
    check(wd)
    catalog = (wd / 'dist/ElTorito.txt').read_text()
    iso = wd / 'dist' / info['image']
    for offset, error in [(510, 'MBR inválido'), (454, 'Partição EFI divergente')]:
        data = bytearray((ROOT / 'dist' / iso.name).read_bytes())
        data[offset] ^= 1
        iso.write_bytes(data)
        check(wd, error)
    for fw, offset, error in [('BIOS', 2048, 'conteúdo BIOS'), ('UEFI', 2048, 'Volume UEFI')]:
        line = next(row for row in catalog.splitlines() if row.startswith('El Torito boot img') and fw in row)
        lba = int(line.split()[-1])
        data = bytearray((ROOT / 'dist' / iso.name).read_bytes())
        data[lba * 2048 + offset] ^= 1
        iso.write_bytes(data)
        check(wd, error)
    shutil.copyfile(ROOT / 'dist' / iso.name, iso)
    for item, error in [('zyos-core/build/kernel.bin', 'Kernel BIOS'),
                        ('zyos-core/build/BOOTX64.EFI', 'Aplicativo UEFI'),
                        ('dist/SHA256SUMS.txt', 'Checksum inconsistente')]:
        target = wd / item
        data = bytearray(target.read_bytes())
        data[0] ^= 1
        target.write_bytes(data)
        check(wd, error)
        shutil.copyfile(ROOT / item, target)
    check(wd)
    personal = ['dados/zyos.img', 'dados/pessoal.img', 'zyos-core/build/volume.img',
                'dist/nota.txt', 'zyos-core/kernel/core.h']
    for item in personal[:-1]:
        (wd / item).parent.mkdir(parents=True, exist_ok=True)
        (wd / item).write_bytes(b'preservar')
    before = {item: (wd / item).read_bytes() for item in personal}
    subprocess.run(['make', '-f', 'Makefile.legacy', '-s', 'clean'], cwd=wd, check=True)
    if iso.exists() or any((wd / item).read_bytes() != data for item, data in before.items()):
        raise RuntimeError('Limpeza incompleta ou alteração fora da lista de saídas.')
    print('Limpeza preservou volumes, fontes e dados não gerados.')


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        exercise(Path(tmp))
