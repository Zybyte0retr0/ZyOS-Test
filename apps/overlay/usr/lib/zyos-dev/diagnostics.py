"""Doctor 2: positive selection of public measurements, never raw command output."""
import json
import os
from pathlib import Path
import platform
import re
import shutil
import subprocess as sp

SECTIONS = ('hardware', 'graphics', 'network', 'boot', 'storage', 'session', 'performance', 'auth')
DETAILS = ('motion', 'video', 'power')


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


def auth():
    import grp
    live = 'boot=live' in Path('/proc/cmdline').read_text().split()
    try:
        member = grp.getgrnam('sudo').gr_gid in {os.getgid(), *os.getgroups()}
    except KeyError:
        member = False
    yield finding('Administração', None if live else member,
                  ('Live · ' if live else 'disco · ') + ('grupo sudo' if member else 'fora do grupo sudo'),
                  'Sessão Live sem sudo geral.' if live else 'Grupo ausente ou permissão por outra regra.',
                  'Confira sudo -l após iniciar o sistema instalado.')
    # passwd -S queries status only. Never read shadow or include names/dates.
    status = run('passwd', '-S', 'root') if os.geteuid() == 0 else None
    fields = status.split() if status else []
    code = fields[1] if len(fields) > 1 else ''
    yield finding('Conta root', {'L': True, 'P': True, 'NP': False}.get(code),
                  {'L': 'bloqueada', 'P': 'senha definida', 'NP': 'sem senha'}.get(code, 'requer consulta administrativa'),
                  'A instalação usa sudo. su pede a senha de root.',
                  'Administrador instalado: use sudo -i e consulte sudo passwd -S root.', 'alta')
    for file in ['su', 'sudo', 'sddm', 'common-auth', 'common-account', 'common-session']:
        yield finding('PAM ' + file, Path('/etc/pam.d', file).is_file(), '/etc/pam.d/' + file,
                      'Configuração ausente.', 'Verifique o pacote responsável antes de encerrar a sessão.', 'alta')
    for pkg in ('sudo', 'libpam-modules', 'libpam-runtime', 'login', 'passwd', 'util-linux'):
        yield finding('Pacote ' + pkg, installed(pkg), 'dpkg-query', 'Pacote não confirmado.',
                      'Confira dpkg --audit e a versão do pacote.')
    keyboard = Path('/etc/default/keyboard')
    if keyboard.exists():
        text = keyboard.read_text(errors='replace')
        model = re.search(r'''(?m)^XKBMODEL=["']?(abnt2|pc105|pc104)["']?\s*$''', text)
        layout = re.search(r'''(?m)^XKBLAYOUT=["']?([a-z,]+)["']?\s*$''', text)
        keyboard_model = model[1] if model else 'modelo não identificado'
        br = layout and 'br' in layout[1].split(',')
        yield finding('Teclado do sistema', None, keyboard_model + (' · BR' if br else ' · BR não confirmado'),
                      'O layout efetivo pode variar por sessão.', 'Confira Caps Lock e o layout sem digitar a senha em texto aberto.')


def session():
    kind = os.environ.get('XDG_SESSION_TYPE', '')
    yield finding('Sessão gráfica', kind in ('x11', 'wayland'),
                  kind if kind in ('x11', 'wayland', 'tty') else 'não identificada',
                  'Consulta fora de uma sessão gráfica.', 'Repita pelo Zynsole.')
    failed = run('systemctl', '--user', '--failed', '--no-legend', '--no-pager', '--plain')
    yield finding('Serviços de usuário', not failed if failed is not None else None,
                  'sem barramento' if failed is None else f'{len(failed.splitlines())} unidades com falha',
                  'D-Bus ou unidade de sessão indisponível.', 'Consulte systemctl --user --failed.')
    for proc in ('plasmashell', 'kwin_wayland' if kind == 'wayland' else 'kwin_x11'):
        present = run('pgrep', '-u', str(os.getuid()), '-x', proc)
        yield finding(proc, True if present else None, 'processo local' if present else 'não detectado',
                      'Processo ausente ou outra sessão.', 'Confira journalctl --user -b sem compartilhar o log bruto.')


def performance():
    mem = dict(re.findall(r'^(MemTotal|MemAvailable|SwapTotal|SwapFree):\s+(\d+)', Path('/proc/meminfo').read_text(), re.M))
    free = int(mem.get('MemAvailable', 0))
    yield finding('RAM e swap', free > int(mem.get('MemTotal', 0)) // 10,
                  ' · '.join(f'{k} {int(v)//1024} MiB' for k, v in mem.items()),
                  'Pouca memória disponível.', 'Confira os processos por RSS. Use zyos-build para limitar tarefas.')
    for key in ('cpu', 'io', 'memory'):
        file = Path('/proc/pressure', key)
        if file.exists():
            avg = re.search(r'some avg10=([0-9.]+)', file.read_text())
            if avg:
                value = float(avg[1])
                yield finding('PSI ' + key, value < 10, f'espera em 10 s · {value:.2f}%',
                              'Disputa pelo recurso na amostra.', 'Repita em repouso e sob carga. Verifique vmstat.')
    for path in ('/sys/block/zram0/disksize',):
        if Path(path).exists():
            yield finding('ZRAM', True, f'{int(Path(path).read_text())//1048576} MiB configurados', '', '')


def collect(sections, *, dns=False):
    from devices import hardware, graphics, power
    from doctor_motion import video, motion, activity
    from connectivity import network
    checks = {'boot': boot, 'storage': storage, 'hardware': hardware,
              'graphics': graphics, 'network': lambda: network(dns=dns or 'network' in (sections or ())), 'session': session,
              'motion': motion, 'video': video, 'power': power,
              'performance': performance, 'auth': auth}
    rows = []
    # Keep the eight public sections for v2 consumers.
    extras = {'session': motion, 'graphics': video}
    for section in dict.fromkeys(sections or SECTIONS):
        try:
            probes = [checks[section]]
            if not sections and section in extras:
                probes.append(extras[section])
            if section == 'performance':
                probes.append(activity)
            for probe in probes:
                for row in probe():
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
    # The existing 'Doctor + DNS' button invokes the bare text command.
    # Export and focused reports remain local unless --network was requested.
    bare = not (args.sections or args.report or args.format or args.output)
    text = render(collect(args.sections, dns=bare), args.format or ('json' if args.report else 'text'))
    if not args.output:
        print(text, end='')
        return
    with open(args.output, 'x', encoding='utf-8',
              opener=lambda name, flags: os.open(name, flags, 0o600)) as report:
        report.write(text)
