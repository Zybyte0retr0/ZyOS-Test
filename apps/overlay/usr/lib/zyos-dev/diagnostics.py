"""Doctor 2: positive selection of public measurements, never raw command output."""
import json
import os
from pathlib import Path
import platform
import shutil
import subprocess as sp

SECTIONS = ('hardware', 'graphics', 'network', 'boot', 'storage')


def run(*args):
    """Bounded local probe. Never interpolate untrusted input or publish its output."""
    try:
        proc = sp.run(args, capture_output=True, stdin=sp.DEVNULL, timeout=5,
                      env={**os.environ, 'LC_ALL': 'C', 'PATH': '/usr/sbin:/usr/bin:/sbin:/bin'},
                      text=True, errors='replace')
        return proc.stdout.strip() if not proc.returncode else None
    except (OSError, sp.TimeoutExpired):
        return None


def finding(check, ok, evidence, cause, advice, severity='aviso'):
    """None is unknown, never considered a pass."""
    return dict(check=check, state='ok' if ok else 'indisponível' if ok is None else 'verificar',
                severity='info' if ok is not False else severity,
                evidence=evidence, cause='' if ok else cause, recommendation='' if ok else advice)


def installed(name):
    return run('dpkg-query', '-W', '-f=${db:Status-Status}', name) == 'installed'


def boot():
    live = 'boot=live' in Path('/proc/cmdline').read_text().split()
    efi = Path('/sys/firmware/efi').is_dir()
    mode = 'UEFI' if efi else 'BIOS'
    if live:
        yield finding('GRUB Live', None, mode + ' · mídia Live', 'O disco instalado não foi iniciado.',
                      'Repita o diagnóstico após iniciar pelo disco.')
    else:
        package = 'grub-efi-amd64' if efi else 'grub-pc'
        yield finding('Manutenção do GRUB', installed(package), f'{mode} · dpkg {package}',
                      'Pacote ausente ou outro carregador em uso.',
                      'Confirme o destino e o firmware antes de intervir. Consulte docs/GRUB.md.')
        if efi:
            esp = run('findmnt', '-n', '-o', 'FSTYPE', '--mountpoint', '/boot/efi')
            yield finding('Partição EFI', esp == 'vfat', 'ESP FAT montada' if esp == 'vfat' else 'FAT não confirmada',
                          'ESP ausente, desmontada ou outro ponto de montagem.',
                          'Confira /etc/fstab e os UUIDs antes de atualizar o GRUB.', 'alta')
        kernel = platform.release()
        for label, path in [('Kernel', 'vmlinuz-' + kernel), ('Initramfs', 'initrd.img-' + kernel),
                            ('Menu GRUB', 'grub/grub.cfg')]:
            try:
                present = (Path('/boot') / path).stat().st_size > 0
            except PermissionError:
                present = None
            except FileNotFoundError:
                present = False
            yield finding(label, present, 'Arquivo em /boot · tamanho não nulo' if present else 'Arquivo não confirmado',
                          'Montagem, atualização incompleta ou permissão de leitura.',
                          'Confira /boot e mantenha o kernel anterior antes de reiniciar.', 'alta')
    for title, cmd, advice in [
        ('Unidades com falha', ('systemctl', '--failed', '--no-legend', '--plain', '--no-pager'),
         'Confira systemctl --failed e journalctl -b.'),
        ('Auditoria de pacotes', ('dpkg', '--audit'), 'Revise dpkg --audit antes de tentar outra atualização.'),
    ]:
        out = run(*cmd)
        yield finding(title, not out if out is not None else None,
                      f'{len(out.splitlines())} linhas' if out is not None else 'Consulta indisponível',
                      'Serviço com falha, instalação parcial ou acesso insuficiente.', advice)


def storage():
    for mount in ('/', '/home', '/boot'):
        total, _, free = shutil.disk_usage(mount)
        ratio = free * 100 // total if total else 0
        yield finding('Espaço ' + mount, ratio >= 10, f'{free // 1048576} MiB disponíveis ({ratio}%)',
                      'Menos de 10% disponíveis.', 'Confira o uso antes de compilar ou atualizar. Não remova o kernel ativo.',
                      'alta' if ratio < 5 else 'aviso')
    ro = os.statvfs('/').f_flag & os.ST_RDONLY
    yield finding('Montagem raiz', not ro, 'somente leitura' if ro else 'leitura e escrita',
                  'Montagem restrita ou erro de disco.', 'Consulte os logs de armazenamento e faça backup.')


def collect(sections):
    from devices import hardware, graphics
    from connectivity import network
    checks = {'boot': boot, 'storage': storage, 'hardware': hardware,
              'graphics': graphics, 'network': network}
    rows = []
    for section in sections or SECTIONS:
        try:
            for row in checks[section]():
                rows.append({'section': section, **row})
        except (OSError, ValueError, sp.SubprocessError):
            rows.append({'section': section, **finding('Leitura', None, 'Dados incompletos',
                         'Recurso ausente ou leitura indisponível.', 'Confira o suporte do dispositivo.')})
    return {'schema': 'zyos.doctor/2', 'checks': rows}


def render(data, fmt):
    if fmt == 'json':
        return json.dumps(data, ensure_ascii=False, indent=2) + '\n'
    lines = ['ZyOS Doctor 2.0 · CEZBYTE']
    for row in data['checks']:
        lines.append('[{section}] {check} · {state} ({severity}) · {evidence}'.format(**row))
        if row['cause']:
            lines.append('  ' + row['cause'] + ' ' + row['recommendation'])
    return '\n'.join(lines) + '\n'


def execute(args):
    text = render(collect(args.sections), args.format or ('json' if args.report else 'text'))
    if not args.output:
        print(text, end='')
        return
    with open(args.output, 'x', encoding='utf-8',
              opener=lambda name, flags: os.open(name, flags, 0o600)) as report:
        report.write(text)
