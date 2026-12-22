"""Fundo RGB do ZyFS 1. A imagem de origem e o disco anterior ficam intactos."""
from pathlib import Path
from PIL import Image, ImageOps
import struct
import zlib

SIZE = (512, 356)
SECTOR = 512
HEADER = 257 * SECTOR
START = HEADER + SECTOR
END = START + 3 * SIZE[0] * SIZE[1]
MAGIC = b'ZYW1'

def clone(path):
    if path.suffix.lower() != '.img' or not path.is_file() or path.stat().st_size != 1048576:
        raise ValueError('Use um arquivo ZyFS .img de 1 MiB.')
    disk = bytearray(path.read_bytes())
    if struct.unpack_from('<IIII',disk) != (0x3153595a,0x5a594f53,2048,zlib.crc32(disk[:12])):
        raise ValueError('Identificação ZyFS inválida.')
    if any(disk[HEADER:END]) and disk[HEADER:HEADER+4] != MAGIC:
        raise ValueError('A região reservada tem dados de outro formato.')
    return disk

def attach(disk, photo):
    if not photo.is_file() or not 0 < photo.stat().st_size <= 4*1024*1024:
        raise ValueError('Use uma imagem local não vazia de até 4 MiB.')
    with Image.open(photo, formats=('PNG','JPEG','WEBP')) as source:
        if source.width*source.height > 16_000_000 or getattr(source,'n_frames',1)!=1:
            raise ValueError('Use uma imagem estática de até 16 milhões de pixels.')
        image = ImageOps.exif_transpose(source).convert('RGB')
        pixels = ImageOps.fit(image, SIZE, method=Image.Resampling.LANCZOS).tobytes()
    disk[HEADER:START] = struct.pack('<4sIII',MAGIC,*SIZE,zlib.crc32(pixels)).ljust(SECTOR,b'\0')
    disk[START:END] = pixels
