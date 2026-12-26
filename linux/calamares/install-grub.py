#!/usr/bin/python3 -I
"""One-shot grubInstall hook. The Calamares target chroot supplies the device."""
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys


OFFLINE = Path('/usr/share/zyos/grub')
ESP = Path('/boot/efi')


def output(*args):
    return subprocess.check_output(args, text=True).strip()


def bios_answers(device):
    disk = Path(device).resolve(strict=True)
    # Reject partitions, a second unrelated disk, and ambiguous multi-disk roots.
    boot = output('findmnt', '-nro', 'SOURCE', '--nofsroot', '-T', '/boot')
    parents = output('lsblk', '-srnpo', 'NAME,TYPE', boot)
    disks = {line.split()[0] for line in parents.splitlines() if line.endswith(' disk')}
    if not disk.is_block_device() or disks != {str(disk)}:
        raise ValueError('O destino BIOS não é o disco único que contém /boot')
    # Debian's multiselect uses the first by-id link for a device. Do not
    # persist a volatile /dev/sdX name if the hardware exposes no serial.
    for link in sorted(Path('/dev/disk/by-id').glob('*')):
        if link.resolve() == disk and not re.search(r'[,\s]', link.name):
            return f'grub-pc grub-pc/install_devices multiselect {link}\n'
    print('GRUB sem ID estável. Confirme o dispositivo na primeira atualização.', file=sys.stderr)
    return ''


def plan(args, uefi):
    if uefi and args == ['--target=x86_64-efi', '--efi-directory=/boot/efi',
                         '--bootloader-id=ZyOS', '--force']:
        if output('findmnt', '-nro', 'FSTYPE', '-M', str(ESP)) != 'vfat':
            raise ValueError('Partição EFI ausente ou inválida')
        if (ESP / 'EFI/ZyOS').exists():
            raise ValueError('Já existe um carregador EFI/ZyOS neste destino')
        return 'grub-efi-amd64', ('grub-efi-amd64 grub2/update_nvram boolean false\n'
                                  'grub-efi-amd64 grub2/force_efi_extra_removable boolean false\n')
    if not uefi and len(args) == 4 and args[:3] == ['--target=i386-pc', '--recheck', '--force']:
        return 'grub-pc', bios_answers(args[3])
    raise ValueError('Opções do instalador incompatíveis com o firmware')


def configure(package, answers):
    env = {**os.environ, 'DEBIAN_FRONTEND': 'noninteractive', 'UCF_FORCE_CONFFOLD': '1'}
    if answers:
        subprocess.run(['debconf-set-selections'], input=answers, text=True, check=True, env=env)
    # Before the first core.img/core.efi exists, Debian configures the package
    # but leaves the actual installation to the command chosen by Calamares.
    subprocess.run(['dpkg', '-i', OFFLINE / (package + '.deb')], check=True, env=env)
    if output('dpkg-query', '-W', '-f=${db:Status-Status}', package) != 'installed':
        raise RuntimeError('Pacote de manutenção do GRUB não configurado')


def fallback(esp):
    # Calamares normally overwrites EFI/BOOT/BOOTX64.EFI even on a shared ESP.
    # Keep its first-boot fallback only if no other system already owns the file.
    target = esp / 'EFI/BOOT/BOOTX64.EFI'
    target.parent.mkdir(exist_ok=True)
    try:
        with (esp / 'EFI/ZyOS/grubx64.efi').open('rb') as src, target.open('xb') as dst:
            shutil.copyfileobj(src, dst)
    except FileExistsError:
        print('Mantido o carregador EFI de contingência existente.')


def main(args):
    if os.geteuid() != 0 or os.path.samefile('/', '/proc/1/root'):
        raise RuntimeError('Uso restrito ao chroot do instalador')
    if any(Path('/boot/grub', core).exists() for core in
           ('core.img', 'i386-pc/core.img', 'x86_64-efi/core.efi', 'stage2')):
        raise RuntimeError('Destino de boot já contém GRUB. Verifique a partição de destino.')
    uefi = Path('/sys/firmware/efi').is_dir()
    package, answers = plan(args, uefi)
    configure(package, answers)
    subprocess.run(['/usr/sbin/grub-install', *args], check=True)
    if uefi:
        fallback(ESP)
    for name in ('grub-pc.deb', 'grub-efi-amd64.deb'):
        (OFFLINE / name).unlink()


if __name__ == '__main__':
    main(sys.argv[1:])
