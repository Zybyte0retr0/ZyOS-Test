"""Confere ferramentas, inspeciona o CD e inicia VMs. A compilação fica no Makefile."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import struct
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
os.chdir(ROOT)
CORE = Path('zyos-core')
BUILD = CORE / 'build'
DIST = Path('dist')
SHARE = Path(os.environ.get('SYS', '/usr')).resolve() / 'share'
OVMF = SHARE / 'OVMF'
VERSION = re.search(r'^#define VERSION "([0-9][a-zA-Z0-9.-]*)"$',
                    (CORE / 'kernel/core.h').read_text(), re.M)
if VERSION is None:
    raise SystemExit('Versão inválida em zyos-core/kernel/core.h')
VERSION = VERSION[1]
IMAGE = f'ZyOS-Core-{VERSION}-x86_64.iso'


def require(condition, message):
    if not condition:
        raise SystemExit(message)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def output(*command):
    result = subprocess.run(command, text=True, capture_output=True, env={**os.environ, 'LC_ALL': 'C'})
    require(result.returncode == 0, f'{command[0]} falhou. {result.stderr.strip()}')
    return result.stdout


def setup():
    print(f'ZyOS Core {VERSION} · verificação local sem instalar pacotes')
    missing = []
    for tool in ('cc', 'ld', 'objcopy', 'objdump', 'make', 'git', 'nasm', 'inkscape',
                 'mformat', 'mmd', 'mcopy', 'xorriso', 'qemu-system-x86_64'):
        if not shutil.which(tool):
            missing.append(tool)
            continue
        flag = '-V' if tool in ('mformat', 'mmd', 'mcopy') else '--version'
        if tool == 'xorriso':
            flag = '-version'
        print(output(tool, flag).splitlines()[0])
    print('Python', sys.version.split()[0])
    try:
        import PIL.Image
        print('Pillow', PIL.__version__)
        if not hasattr(PIL.Image, 'Resampling'):
            missing.append('Pillow >= 9.1')
    except ImportError:
        missing.append('Pillow >= 9.1')
    for name in ('OVMF_CODE_4M.fd', 'OVMF_VARS_4M.fd'):
        path = OVMF / name
        if not path.is_file():
            missing.append(str(path))
        else:
            print(name, 'SHA-256', digest(path.read_bytes()))
    try:
        from importlib.metadata import version, PackageNotFoundError
        print('Playwright', version('playwright'), '· navegador consultado em make test-web')
    except PackageNotFoundError:
        print('Testes Web disponíveis após instalar Playwright e Chromium. Consulte BUILD.md.')
    require(not missing, 'Requisitos ausentes. Consulte BUILD.md. ' + ', '.join(missing))
    DIST.mkdir(exist_ok=True)


def revision():
    if shutil.which('git') and (ROOT / '.git').exists():
        sha = output('git', 'rev-parse', 'HEAD').strip()
        changes = output('git', 'status', '--porcelain', '--', 'zyos-core', 'Makefile', 'scripts/core-*')
        return {'sha': sha, 'core_modified': bool(changes)}
    return {'sha': None, 'core_modified': None}


def inspect(image):
    """Valida os bytes apontados pelo catálogo, não apenas nomes no ISO 9660."""
    raw = image.read_bytes()
    require(0 < len(raw) <= 530432, 'Tamanho da imagem fora do orçamento de 518 KiB.')
    catalog = output('xorriso', '-indev', image, '-report_el_torito', 'plain', '-report_system_area', 'plain')
    rows = re.findall(r'^El Torito boot img\s*:\s+(\d+)\s+(BIOS|UEFI)\s+y\s+none\s+'
                      r'\S+\s+\S+\s+(\d+)\s+(\d+)\s*$', catalog, re.M)
    require(len(rows) == 2 and [row[1] for row in rows] == ['BIOS', 'UEFI'],
            'O catálogo deve ter duas entradas iniciáveis, BIOS e UEFI, sem emulação.')
    require(raw[510:512] == bytes.fromhex('55aa') and any(raw[:440])
            and raw[446] == 0x80 and raw[450] == 0xef and not any(raw[462:510]),
            'MBR inválido ou partição EFI inativa.')
    start, count = struct.unpack_from('<II', raw, 454)
    require((start, count) == (4 * int(rows[1][3]), int(rows[1][2]))
            and start + count <= len(raw) // 512 and len(raw) >= 16 * 63 * 512,
            'Partição EFI divergente ou geometria USB insuficiente.')
    bios = (BUILD / 'cd/bios.img').read_bytes()
    efi = (BUILD / 'cd/efi.img').read_bytes()
    for (num, fw, size, lba), expected in zip(rows, ('bios.img', 'efi.img')):
        require(re.search(rf'^El Torito img path\s*:\s+{num}\s+/{re.escape(expected)}$',
                          catalog, re.M), f'Entrada incorreta em {fw}.')
        offset = int(lba) * 2048
        if fw == 'BIOS':
            # A tabela preenchida pelo xorriso ocupa os bytes 8 a 63.
            disc = raw[offset:offset+len(bios)]
            require(int(size) == 4 and disc[:8] == bios[:8] and disc[64:] == bios[64:],
                    'Carregador ou conteúdo BIOS diferente do compilado.')
            require(struct.unpack_from('<III', disc, 8) == (16, int(lba), len(bios)),
                    'Endereço ou tamanho inválido na tabela de boot.')
            kernel = (BUILD / 'kernel.bin').read_bytes()
            require(kernel and disc[2048:2048+len(kernel)] == kernel, 'Kernel BIOS divergente.')
        else:
            require(int(size)*512 == len(efi) and raw[offset:offset+len(efi)] == efi,
                    'Volume UEFI divergente.')
            with tempfile.TemporaryDirectory() as tmp:
                extracted = Path(tmp) / 'BOOTX64.EFI'
                output('mcopy', '-i', BUILD / 'cd/efi.img', '::/EFI/BOOT/BOOTX64.EFI', extracted)
                loader = extracted.read_bytes()
                visible = Path(tmp) / 'visible.efi'
                output('xorriso', '-osirrox', 'on', '-indev', image, '-extract',
                       '/EFI/BOOT/BOOTX64.EFI', visible)
                require(visible.read_bytes() == loader, 'Aplicativo EFI extraído divergente.')
            require(loader == (BUILD / 'BOOTX64.EFI').read_bytes() and loader[:2] == b'MZ',
                    'Aplicativo UEFI divergente.')
            pe = struct.unpack_from('<I', loader, 60)[0]
            require(loader[pe:pe+6] == b'PE\0\0\x64\x86' and
                    struct.unpack_from('<H', loader, pe+24)[0] == 0x20b and
                    struct.unpack_from('<H', loader, pe+24+68)[0] == 10,
                    'O aplicativo de boot não é EFI PE32+ x86-64.')
    verified = {'version': VERSION, 'image': IMAGE, 'bytes': len(raw), 'sha256': digest(raw),
                'bios_kernel_sha256': digest(kernel), 'bootx64_efi_sha256': digest(loader)}
    return verified, catalog


def package():
    DIST.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=DIST) as tmp:
        work = Path(tmp)
        source = BUILD / 'ZyOS-Core-x86_64.iso'
        image = work / IMAGE
        shutil.copyfile(source, image)
        info, catalog = inspect(image)
        require(Path(str(source)+'.sha256').read_text().split()[0] == info['sha256'],
                'Checksum da compilação divergente.')
        info['revision'] = revision()
        (work / 'ElTorito.txt').write_text(catalog)
        (work / 'build.json').write_text(json.dumps(info, indent=2, sort_keys=True)+'\n')
        (work / 'SHA256SUMS.txt').write_text(f"{info['sha256']}  {IMAGE}\n")
        for path in work.iterdir():
            path.replace(DIST / path.name)
    verify()


def verify():
    info, catalog = inspect(DIST / IMAGE)
    report = json.loads((DIST / 'build.json').read_text())
    require(all(info[k] == report[k] for k in info), 'Metadados inconsistentes.')
    require(catalog == (DIST / 'ElTorito.txt').read_text(), 'Catálogo inconsistente.')
    require((DIST / 'SHA256SUMS.txt').read_text() == f"{info['sha256']}  {IMAGE}\n",
            'Checksum inconsistente.')
    print(catalog, end='')
    print(DIST / IMAGE, info['bytes'], 'bytes · SHA-256', info['sha256'])


def run(uefi):
    image = DIST / IMAGE
    volume = Path('dados/zyos.img')
    volume.parent.mkdir(exist_ok=True)
    if not volume.exists():
        subprocess.run([sys.executable, CORE / 'tools/disk.py', volume, '--exe', BUILD / 'ola.exe'],
                       check=True)
    require(not volume.is_symlink() and volume.is_file() and volume.stat().st_size == 1048576,
            'Use apenas um arquivo de dados ZyFS regular de 1 MiB.')
    args = ['qemu-system-x86_64', '-machine', 'pc', '-accel', 'tcg', '-m', '64',
            '-nic', 'none', '-vga', 'std', '-L', SHARE / 'seabios', '-L', SHARE / 'qemu',
            '-boot', 'order=d', '-cdrom', image, '-drive', f'file={volume},format=raw,if=ide,index=0',
            '-serial', 'stdio']
    with tempfile.TemporaryDirectory() as tmp:
        if uefi:
            variables = Path(tmp) / 'vars.fd'
            shutil.copyfile(OVMF / 'OVMF_VARS_4M.fd', variables)
            args += ['-drive', f'if=pflash,unit=0,format=raw,readonly=on,file={OVMF}/OVMF_CODE_4M.fd',
                     '-drive', f'if=pflash,unit=1,format=raw,file={variables}']
        subprocess.run(args, check=True)


if __name__ == '__main__':
    actions = {'version': lambda: print(VERSION), 'setup': setup, 'iso': package,
               'inspect': verify, 'bios': lambda: run(False), 'uefi': lambda: run(True)}
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=actions)
    try:
        actions[parser.parse_args().action]()
    except (OSError, subprocess.CalledProcessError) as error:
        raise SystemExit(f'{error}. Confira make setup e BUILD.md.') from error
