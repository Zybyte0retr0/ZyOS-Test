"""Compartilha o mesmo PE entre a árvore ISO 9660 e a ESP El Torito."""
from pathlib import Path
import struct
import subprocess
import sys
import tempfile

BLOCK = 2048


def extent(data, pos):
    return struct.unpack_from('<I', data, pos + 2)[0] * BLOCK, struct.unpack_from('<I', data, pos + 10)[0]


def lookup(data, parent, name):
    start, size = extent(data, parent)
    pos = start
    while pos < start + size:
        length = data[pos]
        if not length:
            pos += BLOCK - pos % BLOCK
            continue
        key = data[pos+33:pos+33+data[pos+32]].split(b';')[0]
        if key == name:
            return pos
        pos += length
    raise ValueError(f'Entrada ISO ausente {name!r}')


def build(source, output):
    data = bytearray(source.read_bytes())
    root = 16 * BLOCK + 156
    bios, _ = extent(data, lookup(data, root, b'BIOS.IMG'))
    esp, size = extent(data, lookup(data, root, b'EFI.IMG'))
    record = root
    for name in (b'EFI', b'BOOT', b'BOOTX64.EFI'):
        record = lookup(data, record, name)
    # O FAT recém-formatado aloca o executável em clusters contíguos.
    # Recusar outra disposição em vez de criar uma referência ISO inválida.
    loader = Path('build/BOOTX64.EFI').read_bytes()
    offset = data.index(loader, esp, esp + size)
    if offset % BLOCK or extent(data, record)[1] != 1 or any(data[:512]):
        raise ValueError('Layout ISO/FAT incompatível')
    for pos, value in ((record + 2, offset // BLOCK), (record + 10, len(loader))):
        struct.pack_into('<I', data, pos, value)
        struct.pack_into('>I', data, pos + 4, value)
    with tempfile.TemporaryDirectory() as tmp:
        mbr = Path(tmp) / 'mbr.bin'
        subprocess.run(['nasm', '-f', 'bin', f'-DBIOS_SECTOR={bios//512}',
                        f'-DESP_SECTOR={esp//512}', f'-DESP_COUNT={size//512}',
                        'boot/mbr.asm', '-o', mbr], check=True)
        data[:512] = mbr.read_bytes()
    source.write_bytes(data)
    source.replace(output)


if __name__ == '__main__':
    build(Path(sys.argv[1]), Path(sys.argv[2]))
