"""ZyOS Developer Center · operações sem shell e privilégios sob demanda."""
import argparse
import os
from pathlib import Path
import platform
import re
import shutil
import subprocess as sp
import sys

PROFILES = {
    'web': 'nodejs npm yarnpkg',
    'backend': 'php-cli composer ruby sqlite3',
    'fullstack': 'nodejs npm python3-venv sqlite3',
    'python': 'python3-pip python3-venv pipx',
    'dados': 'python3-numpy python3-pandas python3-scipy',
    'ia': 'python3-torch libonnxruntime-dev',
    'mobile': 'adb fastboot default-jdk',
    'cpp': 'build-essential cmake gdb clang llvm',
    'rust': 'cargo rustc',
    'devops': 'podman distrobox uidmap slirp4netns',
    'sistemas': 'nasm qemu-system-x86 ovmf virt-manager',
    'vibecoding': 'nodejs npm git ripgrep pipx',
    'go': 'golang-go',
    'java': 'default-jdk maven gradle',
    'shell': 'zsh',
    'bancos': 'postgresql-client mariadb-client redis-tools sqlite3',
}
TOOLS = 'git python3 node npm gcc g++ cmake gdb make go rustc java ruby php podman'.split()


def version():
    try:
        release = platform.freedesktop_os_release()
    except OSError:
        release = {}
    return 'ZyOS ' + (release.get('VERSION_ID') if release.get('ID') == 'zyos' else 'versão não identificada')


def probe(command, *, timeout=6, empty='sem ocorrências'):
    try:
        result = sp.run(command.split(), text=True, errors='replace', stdout=sp.PIPE,
                        stderr=sp.DEVNULL, timeout=timeout, stdin=sp.DEVNULL)
    except (OSError, sp.TimeoutExpired):
        return 'indisponível'
    return result.stdout.strip() or (empty if not result.returncode else 'indisponível')


def installed(package):
    return probe('dpkg-query -W -f=${db:Status-Status} ' + package) == 'installed'


def boot_report():
    """Read-only check. The current boot mode alone cannot select an install disk."""
    try:
        live = 'boot=live' in Path('/proc/cmdline').read_text().split()
    except OSError:
        return 'GRUB · modo de inicialização indisponível'
    if live:
        return 'GRUB · sessão Live, verifique o carregador após iniciar pelo disco instalado'
    uefi = Path('/sys/firmware/efi').is_dir()
    mode, package = ('UEFI', 'grub-efi-amd64') if uefi else ('BIOS', 'grub-pc')
    if installed(package):
        return f'GRUB · {mode} · pacote {package} instalado'
    return (f'GRUB · {mode} · pacote {package} não confirmado. Atualizações podem não '
            'chegar ao disco. Confira o carregador em uso antes de fazer alterações.')


def report(section):
    if section in ('info', 'doctor', 'hardware', 'drivers', 'ai'):
        print(platform.freedesktop_os_release()['PRETTY_NAME'], '·', platform.release())
        cpu = Path('/proc/cpuinfo').read_text().splitlines()
        print(next((x.split(':')[-1].strip() for x in cpu if x.startswith('model name')), platform.machine()))
        print(probe('free -h'))
        print(probe('df -h / /home'))
        print(probe('lspci -nnk'))
        for vram in Path('/sys/class/drm').glob('card*/device/mem_info_vram_total'):
            try:
                print(vram.parents[1].name, int(vram.read_text()) // 1048576, 'MiB VRAM')
            except (OSError, ValueError):
                continue
    if section == 'doctor':
        print(boot_report(), flush=True)
    groups = {
        'hardware': ['lsusb', 'kscreen-doctor -o', 'nmcli device status'],
        'drivers': ['glxinfo -B', 'vulkaninfo --summary', 'journalctl -k -b -g firmware -n 25 --no-pager'],
        'doctor': ['systemctl --failed --no-pager', 'dpkg --audit', 'nmcli general status',
                   'ip route show default', 'getent hosts deb.debian.org'],
        'ai': ['systemctl is-active ollama.service', 'nvidia-smi -L', 'rocminfo', 'vulkaninfo --summary'],
        'dev': ['systemctl is-active NetworkManager'],
    }
    for name, commands in groups.items():
        if section in (name, 'doctor'):
            for command in commands:
                empty = 'nenhuma rota padrão' if command.startswith('ip route') else 'sem ocorrências'
                print('\n' + command + '\n' + probe(command, empty=empty)[:3500], flush=True)
    if section in ('doctor', 'hardware'):
        for t in Path('/sys/class/thermal').glob('thermal_zone*/temp'):
            try:
                print(t.with_name('type').read_text().strip(), int(t.read_text()) / 1000, '°C')
            except (OSError, ValueError):
                continue
    if section in ('dev', 'info', 'doctor'):
        for tool in TOOLS:
            print(tool.ljust(12), probe(tool + (' version' if tool == 'go' else ' --version')).splitlines()[0], flush=True)
    if section in ('ai', 'doctor'):
        for tool in ['ollama', 'codex', 'llama-cli']:
            print(tool, shutil.which(tool) or 'ausente no PATH')
        print('A presença de um driver não confirma inferência acelerada.')


def profile(name, action):
    packages = PROFILES[name].split()
    for pkg in packages:
        print(pkg, 'instalado' if installed(pkg) else 'ausente', flush=True)
    if action == 'plan':
        sp.run(['apt-cache', 'policy', *packages], check=True)
        simulation = sp.check_output(['apt-get', '--simulate', 'install', *packages],
                                     text=True, env={**os.environ, 'LC_ALL': 'C'})
        print(simulation)
        new = re.findall(r'^Inst (\S+) \(', simulation, re.M)
        if new:
            records = sp.check_output(['apt-cache', '--no-all-versions', 'show', *new],
                                      text=True, errors='replace')
            sizes = re.findall(r'^Installed-Size: (\d+)$', records, re.M)
            if len(sizes) == len(new):
                print(f'Pacotes novos com dependências · ~{sum(map(int, sizes))/1024:.1f} MiB')
        print('Confira a estimativa final de espaço e atualizações no APT antes de aceitar.')
        return
    if action in ('remove', 'upgrade'):
        packages = [p for p in packages if installed(p)]
        if not packages:
            return
    verb = 'remove' if action == 'remove' else 'install'
    options = ['--only-upgrade'] if action == 'upgrade' else []
    print('Confira as dependências e o espaço no APT. A remoção pode afetar outros perfis.')
    if not sys.stdin.isatty() or input(f'Confirmar {action} de {" ".join(packages)}? [s/N] ').lower() != 's':
        raise RuntimeError('Operação cancelada')
    sp.run(['sudo', 'apt-get', verb, *options, *packages], check=True)
    if action == 'upgrade':
        sp.run(['dpkg', '--audit'], check=True)
    else:
        for pkg in packages:
            if installed(pkg) != (action == 'install'):
                raise RuntimeError(f'Estado inesperado de {pkg}')
    print('Operação concluída.')


def main():
    parser = argparse.ArgumentParser(prog='zyos', description='ZyOS · CEZBYTE')
    parser.add_argument('--version', action='version', version=version())
    commands = parser.add_subparsers(dest='command', required=True)
    for name, description in [('help', 'Mostrar comandos'), ('info', 'Sistema e ferramentas'),
                              ('hardware', 'Dispositivos, telas e temperaturas'),
                              ('drivers', 'Drivers ativos e firmware'), ('logs', 'Avisos do boot'),
                              ('update', 'Atualizar índices e pacotes com sudo')]:
        commands.add_parser(name, help=description, description=description)
    # -I deliberately excludes the script directory. Import only our packaged siblings.
    if str(Path(__file__).resolve().parent) not in sys.path:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
    import diagnostics
    doc = commands.add_parser('doctor', help='Diagnóstico com DNS Debian. Use --report para coleta local')
    for section in diagnostics.SECTIONS + diagnostics.DETAILS:
        doc.add_argument('--' + section, dest='sections', action='append_const', const=section, help='Verificar ' + section)
    doc.add_argument('--report', action='store_true', help='Gerar relatório JSON por padrão')
    doc.add_argument('--format', choices=['text', 'json'], help='Formato da saída')
    doc.add_argument('--output', metavar='ARQUIVO', help='Criar arquivo privado sem sobrescrever')
    ai = commands.add_parser('ai', help='Recursos locais e modelos Ollama')
    ai.add_argument('action', choices=['status', 'list'])
    dev = commands.add_parser('dev', help='Perfis APT e versões dos runtimes')
    dev.add_argument('action', choices=['status', 'list', 'plan', 'install', 'upgrade', 'remove'])
    dev.add_argument('profile', nargs='?', choices=PROFILES)
    args = parser.parse_args()
    if args.command == 'help':
        parser.print_help()
    elif args.command == 'dev' and args.action != 'status':
        if args.action == 'list':
            for key, value in PROFILES.items():
                print(key.ljust(15), value)
        elif not args.profile:
            parser.error('Selecione um perfil com zyos dev list.')
        else:
            profile(args.profile, args.action)
    elif args.command == 'doctor':
        diagnostics.execute(args)
    elif args.command == 'logs':
        sp.run(['journalctl', '-b', '-p', 'warning', '-n', '80', '--no-pager'], check=True)
    elif args.command == 'ai' and args.action == 'list':
        sp.run(['ollama', 'ls'], check=True, timeout=15,
               env={**os.environ, 'OLLAMA_HOST': '127.0.0.1:11434'})
    elif args.command == 'update':
        # Cada kernel do Debian é um pacote novo; upgrade sozinho o deixaria retido.
        for operation in (['update', '--error-on=any'], ['upgrade', '--with-new-pkgs']):
            sp.run(['sudo', 'apt-get', *operation], check=True)
    else:
        report(args.command)


if __name__ == '__main__':
    try:
        main()
    except (OSError, sp.SubprocessError, RuntimeError, EOFError) as exc:
        sys.exit(f'Falha na operação · {exc}')
