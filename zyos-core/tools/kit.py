"""Empacota a ISO e um volume novo para executar o Core em uma VM QEMU."""
import hashlib
import re
from verify import REPORT, check_release
import subprocess
import sys
import tempfile
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

version = re.search(r'^#define VERSION "([0-9][a-zA-Z0-9.-]*)"$',
                    Path('kernel/core.h').read_text(), re.M)
if not version:
    raise SystemExit("Versão inválida em kernel/core.h")
release = 'ZyOS-Core-' + version[1]
build = Path('build')
image = build/'ZyOS-Core-x86_64.iso'
iso_name = release+'-x86_64.iso'
disk_name = release+'.img'
options = (f'-machine pc -accel tcg -m 64 -vga std -nic none -boot d -cdrom {iso_name} '
           f'-drive file={disk_name},if=ide,index=0,format=raw')

def pack():
    check_release()
    digest = hashlib.sha256(image.read_bytes()).hexdigest()
    if digest != (build/(image.name+'.sha256')).read_text().split()[0]:
        raise SystemExit('ISO divergente. Refaça o build.')
    with tempfile.TemporaryDirectory() as tmp:
        disk = Path(tmp)/disk_name
        subprocess.run([sys.executable, 'tools/disk.py', disk, '--exe', 'build/ola.exe',
                        '--wallpaper', 'build/horizonte.png'], check=True)
        with ZipFile(build/(release+'-QEMU.zip'), 'w', compression=ZIP_DEFLATED) as z:
            z.write(image, iso_name)
            z.write(REPORT, 'validation.json')
            z.writestr(iso_name+'.sha256', digest+'  '+iso_name+'\n')
            z.write(disk, disk_name)
            for launcher, volume in [('iniciar', disk_name), ('iniciar-pessoal', 'pessoal.img')]:
                args = options.replace(disk_name, volume)
                z.writestr(launcher+'.sh', '#!/bin/sh\nset -eu\ncd "$(dirname "$0")"\n'
                           f'test -f {volume} || {{ echo "Falta {volume}. Consulte README.md"; exit 1; }}\n'
                           'exec qemu-system-x86_64 '+args+'\n')
                z.writestr(launcher+'.cmd', '@echo off\r\ncd /d "%~dp0"\r\n'
                           f'if not exist {volume} (echo Falta {volume}. Consulte README.md & pause & exit /b 1)\r\n'
                           'qemu-system-x86_64.exe '+args+'\r\nif errorlevel 1 pause\r\n')
            z.write('build/ola.exe','examples/ola.exe')
            for doc in ('README.md','TESTES.md','WINDOWS.md','CHANGES.md','GAMES.md',
                        'examples/ola.asm','assets/themes.json',
                        'tools/disk.py','tools/wallpaper.py','tools/export.py','optional/zyos-play'):
                z.write(doc)

if __name__ == '__main__':
    pack()
