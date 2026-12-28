"""Boot two independent, checksum-verified Live systems on the same worker and accelerator."""
from pathlib import Path
import os
import subprocess
import sys
from statistics import median
from display import observe
import time

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from accelerator import diagnose_process, select_accelerator

tcg = os.getenv('ZYOS_BENCH_TCG') == '1'
report_path = Path('out/next/RESPONSE-TCG.md' if tcg else 'out/next/RESPONSE.md')
label_accel = 'TCG (emulação, sem equivalência com desempenho físico)' if tcg else 'KVM'
print(f'Comparação Alpha 6 e Alpha 7 · {label_accel}', flush=True)
samples = {}
apps = {'konsole': 'Zynsole', 'kate': 'ZyScript', 'dolphin': 'Zyrchives', 'chromium': 'Chromium',
        'systemsettings': 'Configurações', 'menu': 'Menu', 'zyos-developer': 'Developer Center',
        'plasma-systemmonitor': 'Monitor'}
idle = ['RAM (MiB)', 'CPU (%)', 'PSI memória some (ms)', 'Leitura CD (KiB)', 'CD ocupado (ms)']
resolution = None

profile = os.getenv('ZYOS_PROFILE') == '1'
clients = os.getenv('ZYOS_CLIENTS') == '1'
boots = 1 if profile else (2 if clients else 5)
for number in range(boots):
    for version in ([6, 7] if number % 2 == int(clients) else [7, 6]):
        root = Path(sys.argv[1]) / str(version)
        mode = 'Profile' if profile else ('Apps' if number == 0 else 'Boot')
        if clients:
            mode = 'Clients'
        serial = root / 'serial'
        serial.write_text('')
        (root / 'qmp').unlink(missing_ok=True)
        print(f'Alpha {version} · boot {number + 1}/{boots} · {mode}', flush=True)
        try:
            accel = 'tcg' if tcg else select_accelerator(require_kvm=True)
            if not tcg and accel != 'kvm':
                raise RuntimeError(f'acelerador incompatível: {accel}')
        except RuntimeError as exc:
            reason = f'BLOQUEADO — Alpha {version}, boot {number + 1}/{boots} exige KVM funcional. {exc}'
            report_path.write_text(f'# Responsividade Live\n\n{reason}\n')
            sys.exit(reason)
        cmd = ['qemu-system-x86_64', '-machine', 'q35', '-accel', accel, '-cpu', 'max' if tcg else 'host',
               '-m', '4096', '-smp', '2', '-nic', 'none', '-display', 'none', '-monitor', 'none',
               '-qmp', f'unix:{root}/qmp,server=on,wait=off',
               '-vga', 'virtio', '-serial', f'file:{serial}', '-smbios', f'type=1,product=ZyOS-QA,version={mode}',
               '-cdrom', root / 'live.iso', '-kernel', root / 'kernel', '-initrd', root / 'initrd',
               '-append', 'boot=live components username=zyos hostname=zyos locales=pt_BR.UTF-8 '
               'keyboard-layouts=br keyboard-model=abnt2 live-config.nocomponents=sudo,policykit quiet splash']
        start = time.monotonic()
        with subprocess.Popen(cmd) as vm:
            try:
                diagnose_process(vm.pid, 'qemu-live')
                pending = set()
                timeout = (400 if mode == 'Apps' else 120) * (5 if tcg else 1)
                while time.monotonic() - start < timeout:
                    if vm.poll() is not None:
                        raise RuntimeError('QEMU encerrou antes da sessão')
                    for line in serial.read_text(errors='ignore').split('\n')[:-1]:
                        if not line.startswith('RESP ') or line in pending:
                            continue
                        pending.add(line)
                        elapsed = round((time.monotonic()-start)*1000)
                        print(version, number, elapsed, line.strip())
                        key, *rest = line.split()[1:]
                        if key == 'ERROR':
                            raise RuntimeError(line)
                        if key == 'SESSION' and rest != ['wayland']:
                            raise RuntimeError('Sessão não é Wayland')
                        if key in ('PANEL', 'SESSION'):
                            samples.setdefault((version, key), []).append(elapsed)
                        if key == 'IDLE':
                            for field, value in zip(idle, rest, strict=True):
                                samples.setdefault((version, field), []).append(float(value))
                        if key == 'APP':
                            name, *values = rest
                            samples[version, name] = list(map(int, values))
                        if key == 'PROFILE':
                            samples.setdefault((version, key), []).append(rest[0])
                        if key == 'DONE':
                            if clients:
                                for client in ('chromium', 'dolphin', 'kate', 'konsole'):
                                    if len(samples.pop((version, client), [])) != 11:
                                        raise RuntimeError('Amostras incompletas de ' + client)
                            size, menu = observe(root, mode == 'Apps')
                            print(version, number, 'QMP', size)
                            if resolution is not None and size != resolution:
                                raise RuntimeError(f'Resoluções divergentes {size} e {resolution}')
                            resolution = size
                            if mode == 'Apps':
                                print(version, number, elapsed, 'RESP APP menu', *menu)
                                samples[version, 'menu'] = menu
                            break
                    else:
                        time.sleep(.05)
                        continue
                    break
                else:
                    raise RuntimeError(f'Sem resposta da Alpha {version}')
            finally:
                vm.terminate()

if clients:
    sys.exit(0)
if profile:
    if any(samples.get((v, 'PROFILE')) != ['panel', 'idle', 'clients'] for v in (6, 7)):
        raise RuntimeError('Perfil incompleto')
    sys.exit(0)

rows = ['# Responsividade Live', '',
        f'{label_accel}, 2 vCPUs, 4 GiB, virtio {resolution[0]}×{resolution[1]}, sem rede, ISO em CD virtual e overlay em RAM.',
        'Medianas de cinco boots diretos até autostart e resposta do painel. '
        'Recursos coletados 12 s depois por 5 s. RAM ao fim da janela.',
        'Clientes XWayland com conteúdo e ping EWMH. Menu via Alt+F1 até mudança visual '
        'central sobre uma janela cinza de controle, confirmada por Esc. Uma estreia e mediana de dez reaberturas por programa.',
        'Diferença = Alpha 7 − Alpha 6. Melhoria = redução relativa à Alpha 6. '
        'Login com senha e desbloqueio indisponíveis no Live.', '',
        '| Operação | Alpha 6 | Alpha 7 | Diferença | Melhoria % |',
        '|---|---:|---:|---:|---:|']
missing = []


def compare(label, values):
    a, b = values
    left, right = ('—' if v is None else f'{v:g}' for v in values)
    diff = gain = '—'
    if a is not None and b is not None:
        diff = f'{b-a:+.3f}'
        if a:
            gain = f'{100*(a-b)/a:+.2f}%'
    rows.append(f'| {label} | {left} | {right} | {diff} | {gain} |')


for name in ['SESSION', 'PANEL', *idle, *apps]:
    count = 11 if name in apps else 5
    pair = [samples.get((version, name), []) for version in (6, 7)]
    for version, series in zip((6, 7), pair):
        if len(series) != count:
            missing.append(f'Alpha {version} {name} ({len(series)}/{count})')
    if name in apps:
        compare(apps[name] + ' · primeira (ms)', [v[0] if v else None for v in pair])
        compare(apps[name] + ' · seguintes (ms)', [median(v[1:]) if len(v) == count else None for v in pair])
    else:
        label = {'SESSION': 'Boot até autostart (ms)', 'PANEL': 'Boot até painel (ms)'}.get(name, name)
        compare(label, [median(v) if len(v) == count else None for v in pair])
if missing:
    rows.extend(['', 'Séries incompletas — ' + ', '.join(missing)])
report = '\n'.join(rows) + '\n'
print(report)
report_path.write_text(report)
if missing:
    sys.exit('Amostras incompletas')
