"""Sondas locais de leitura. Exporte apenas contagens e categorias conhecidas."""
from pathlib import Path
import re
import json

from diagnostics import finding, run

SYS = Path('/sys')
PROC = Path('/proc')
UDEV = Path('/run/udev/data')


def read(path):
    try:
        return path.read_text(errors='replace').strip()
    except OSError:
        return ''


def number(path, low, high):
    raw = read(path)
    if re.fullmatch(r'-?[0-9]{1,10}', raw) and low <= int(raw) <= high:
        return int(raw)
    return None


def power():
    sources = SYS / 'class/power_supply'
    batteries = []
    online = []
    for source in sources.glob('*'):
        kind = read(source / 'type')
        if read(source / 'scope') == 'Device' or read(source / 'present') == '0':
            continue
        if kind == 'Battery':
            batteries.append(source)
        elif kind in ('Mains', 'USB', 'USB_C', 'USB_PD', 'Wireless'):
            current = number(source / 'online', 0, 1)
            if current is not None:
                online.append(current)
    ac = ('conectada' if any(online) else 'desconectada') if online else 'desconhecida'
    yield finding('Alimentação', True if batteries or online else None,
                  f'Baterias {len(batteries)} · fonte externa {ac}',
                  'Fonte sem telemetria ACPI.', 'Confira o UPower em um notebook.')
    states = {'Discharging': 'descarregando', 'Charging': 'carregando',
              'Full': 'cheia', 'Not charging': 'sem recarga'}
    for i, battery in enumerate(sorted(batteries), 1):
        status = states.get(read(battery / 'status'), 'estado desconhecido')
        capacity = number(battery / 'capacity', 0, 100)
        evidence = f'{capacity}% · {status}' if capacity is not None else status
        seconds = number(battery / 'time_to_empty_now', 1, 604800)
        if status == 'descarregando' and seconds is not None:
            evidence += f' · estimativa do dispositivo {seconds // 60} min'
        yield finding(f'Bateria {i}', True if capacity is not None else None, evidence,
                      'Carga não informada.', 'Confira o indicador do Plasma e o UPower.')

    lids = set()
    for path in PROC.glob('acpi/button/lid/*/state'):
        match = re.fullmatch(r'state:\s*(open|closed)', read(path))
        if match:
            lids.add('aberta' if match[1] == 'open' else 'fechada')
    yield finding('Tampa ACPI', True if lids else None, ', '.join(sorted(lids)) or 'Sem leitura',
                  'Sensor de tampa ausente ou inacessível.', 'Confira a política do PowerDevil.')
    profile = run('busctl', '--auto-start=no', 'get-property',
                  'org.freedesktop.UPower.PowerProfiles', '/org/freedesktop/UPower/PowerProfiles',
                  'org.freedesktop.UPower.PowerProfiles', 'ActiveProfile')
    label = {'s "power-saver"': 'economy', 's "balanced"': 'balanced',
             's "performance"': 'performance'}.get(profile)
    yield finding('Perfil de energia', True if label else None, label or 'Perfil desconhecido',
                  'Serviço inativo ou ausente.', 'Consulte zyos-power list.')
    temp = [number(path, -40000, 150000) for path in SYS.glob('class/thermal/thermal_zone*/temp')]
    temp = [value for value in temp if value is not None]
    yield finding('Sensores térmicos', True if temp else None,
                  f'{len(temp)} zonas · maior leitura {max(temp) / 1000:.1f} °C' if temp else 'Sem leitura',
                  'Sensores ACPI indisponíveis.', 'Consulte sensors e os limites do fabricante.')
    modes = set(read(SYS / 'power/state').split()) & {'mem', 'freeze', 'standby'}
    yield finding('Suspensão anunciada pelo kernel', True if modes else None,
                  ', '.join(sorted(modes)) or 'Sem modo de suspensão',
                  'Suporte do kernel ou firmware ausente.', 'Confira o ACPI. Teste a retomada após a instalação.')


def machine():
    # Publish only recognized families/SKUs. DMI and arbitrary CPU strings
    # can include user-controlled text in virtual machines.
    text = read(PROC / 'cpuinfo')
    models = set(re.findall(r'^model name\s*:\s*(.+)$', text, re.M))
    parts = set()
    for model in models:
        for brand, pattern in (
            ('Intel Core', r'\bi[3579]-\d{3,5}[A-Z]{0,3}\b'),
            ('AMD', r'\bRyzen [3579] (?:PRO )?\d{4}[A-Z0-9]{0,4}\b'),
            ('AMD', r'\bEPYC \d[A-Z0-9]\d{2}[A-Z]?\b'),
            ('Intel Xeon', r'\b(?:Platinum|Gold|Silver|Bronze) \d{4}[A-Z]{0,2}\b'),
        ):
            match = re.search(pattern, model)
            if match:
                parts.add(brand + ' ' + match[0])
    yield finding('Modelo da CPU', True if parts else None, ', '.join(sorted(parts)) or 'Modelo não identificado',
                  'SKU fora do catálogo restrito.', 'Confira localmente com lscpu.')
    kernel = re.match(r'\d+\.\d+\.\d+(?:\+deb\d+)?(?:-\d+)?(?:-amd64)?', read(PROC / 'sys/kernel/osrelease'))
    yield finding('Versão do kernel', True if kernel else None, kernel[0] if kernel else 'Sem leitura',
                  'Versão não identificada.', 'Confira uname -r.')
    index = 0
    for drive in sorted((SYS / 'block').glob('*')):
        if not re.fullmatch(r'(?:sd|vd|xvd)[a-z]+|nvme\d+n\d+|mmcblk\d+', drive.name):
            continue
        sectors = read(drive / 'size')
        if re.fullmatch(r'\d{1,17}', sectors):
            index += 1
            kind = {'0': 'não rotacional', '1': 'rotacional'}.get(read(drive / 'queue/rotational'), 'tipo incerto')
            yield finding(f'Disco {index}', True, f'{int(sectors)*512/1e9:.1f} GB · {kind}', '', '')


def screen_modes():
    # KScreen reports the active ID separately. An advertised mode alone
    # does not establish the current size or refresh rate.
    try:
        outputs = json.loads(run('kscreen-doctor', '-j') or '{}').get('outputs', [])
        for output in outputs:
            if not output.get('enabled') or not output.get('connected'):
                continue
            for mode in output.get('modes', []):
                if 'id' not in mode or mode['id'] != output.get('currentModeId'):
                    continue
                width, height = int(mode['size']['width']), int(mode['size']['height'])
                hz = float(mode['refreshRate'])
                if 0 < width <= 32768 and 0 < height <= 32768 and 0 < hz <= 2000:
                    yield f'{width}×{height} · {hz:.2f} Hz'
                    break
    except (ValueError, AttributeError, KeyError, TypeError, OverflowError, RecursionError):
        return


def hardware():
    yield from machine()
    flags = [set(line.split()) for line in re.findall(r'^flags[ \t]*:[ \t]*(.*)$',
                                                     read(PROC / 'cpuinfo'), re.M) if line]
    common = set.intersection(*flags) if flags else set()
    features = [f'{key.upper()} {"sim" if key in common else "não"}'
                for key in ('avx', 'avx2', 'fma', 'bmi2')]
    yield finding('Instruções comuns da CPU', True if flags else None,
                  ' · '.join(features) if flags else 'Sem dados de instruções',
                  'CPU ou ambiente sem flags x86.', 'Confira lscpu antes de escolher binários otimizados.')
    for label, pattern in [('USB HID', 'bus/usb/drivers/usbhid/*:*'),
                           ('Brilho da tela', 'class/backlight/*/max_brightness'),
                           ('Áudio ALSA', 'class/sound/card[0-9]*')]:
        count = sum(1 for _ in SYS.glob(pattern))
        yield finding(label, True if count else None, f'Dispositivos {count}',
                      'Dispositivo ausente ou driver indisponível.', 'Confira os dispositivos e o firmware.')
    touchpads = 0
    for event in SYS.glob('class/input/event*/dev'):
        dev = read(event)
        if re.fullmatch(r'\d+:\d+', dev):
            touchpads += 'E:ID_INPUT_TOUCHPAD=1' in read(UDEV / ('c' + dev)).splitlines()
    yield finding('Touchpad', True if touchpads else None, f'Dispositivos udev {touchpads}',
                  'Touchpad ausente ou não reconhecido.', 'Confira o libinput e o suporte I²C ou PS/2.')
    yield from power()
    messages = run('journalctl', '-q', '-k', '-b', '-o', 'cat', '-n', '50', '--no-pager',
                   '--grep=(?i)firmware.*(failed|missing|not found)|failed.*firmware')
    count = len((messages or '').splitlines())
    yield finding('Avisos de firmware', False if count else None, f'Linhas observadas {count} (limite 50)',
                  'Possível falha de carregamento.' if count else 'Nenhuma ocorrência visível ou acesso restrito.',
                  'Confira journalctl -k -b e o firmware do dispositivo. Alguns arquivos são opcionais.')


def renderer(label, output):
    matches = re.findall(r'^OpenGL renderer string:\s*(.+)$', output or '', re.M)
    acceleration = re.search(r'^\s*Accelerated:\s*(yes|no)\s*$', output or '', re.M)
    software = re.search(r'llvmpipe|softpipe|swrast|software rasterizer|swiftshader',
                         ' '.join(matches), re.I)
    if software or (acceleration and acceleration[1] == 'no'):
        return finding(label, False, 'Renderização por software',
                       'Modo seguro, máquina virtual ou driver sem aceleração.',
                       'Confira o DRM, Mesa e a sessão normal antes de comparar desempenho.')
    accelerated = bool(matches and acceleration and acceleration[1] == 'yes')
    evidence = 'Aceleração declarada' if accelerated else 'Aceleração não confirmada'
    if matches:
        for token in ('Intel', 'AMD', 'NVIDIA', 'virgl', 'Mesa'):
            if token.lower() in matches[0].lower():
                evidence += ' · ' + token
                break
    return finding(label, True if accelerated else None,
                   evidence,
                   'Sessão ausente ou renderizador sem indicador explícito.',
                   'Compare glxinfo -B e as informações do KWin na sessão gráfica.')


def graphics():
    drm = SYS / 'class/drm'
    drivers = set()
    for driver in drm.glob('card[0-9]*/device/driver'):
        try:
            name = driver.readlink().name
        except OSError:
            continue
        drivers.add(name if name in {'i915', 'xe', 'amdgpu', 'radeon', 'nouveau', 'nvidia',
                                    'virtio_gpu', 'vmwgfx', 'qxl', 'simple-framebuffer'} else 'outro')
    yield finding('Driver DRM', True if drivers else None,
                  ', '.join(sorted(drivers)) or 'Sem driver identificado',
                  'Driver sem vínculo DRM ou modo gráfico seguro.', 'Confira lspci -nnk e o firmware.')
    displays = [path for path in drm.glob('card*-*/status') if read(path) == 'connected']
    hdmi = sum('HDMI' in path.parent.name for path in displays)
    yield finding('Monitores', True if displays else None, f'Conectados {len(displays)} · HDMI {hdmi}',
                  'Saída sem sinal ou não exposta ao DRM.', 'Confira kscreen-doctor -o na sessão Plasma.')

    modes = list(screen_modes())
    yield finding('Modos ativos', True if modes else None, ' / '.join(modes) or 'Sem leitura do KScreen',
                  'Saídas indisponíveis ou inativas.', 'Execute kscreen-doctor -o na sessão gráfica.')
    vendors = {'0x8086': 'Intel', '0x1002': 'AMD', '0x10de': 'NVIDIA', '0x1af4': 'VirtIO'}
    for card in drm.glob('card[0-9]*/device'):
        vendor = vendors.get(read(card / 'vendor'))
        product = read(card / 'device')
        if vendor and re.fullmatch(r'0x[0-9a-f]{4}', product):
            label = ' HD Graphics 4000 móvel' if vendor == 'Intel' and product == '0x0166' else ''
            yield finding('GPU PCI', True, vendor + label + ' · dispositivo ' + product, '', '')

    yield renderer('OpenGL (GLX)', run('glxinfo', '-B'))
    kwin = run('busctl', '--user', '--auto-start=no', 'call', 'org.kde.KWin',
               '/KWin', 'org.kde.KWin', 'supportInformation')
    info = (kwin or '').replace('\\n', '\n')
    yield renderer('Compositor KWin', info)
    interface = re.search(r'^OpenGL platform interface:\s*(EGL|GLX)\s*$', info, re.M)
    yield finding('Interface OpenGL do KWin', True if interface else None,
                  interface[1] if interface else 'Sem leitura',
                  'Sessão ou informação indisponível.', 'Confira o compositor na sessão Plasma.')
    vulkan = run('vulkaninfo', '--summary')
    types = re.findall(r'^\s*deviceType\s*=\s*PHYSICAL_DEVICE_TYPE_(\w+)', vulkan or '', re.M)
    gpu = sum(kind in ('INTEGRATED_GPU', 'DISCRETE_GPU', 'VIRTUAL_GPU') for kind in types)
    cpu = types.count('CPU')
    yield finding('Vulkan', True if gpu else False if cpu else None, f'GPUs {gpu} · CPU {cpu}',
                  'API opcional ou suporte apenas por software.', 'Confira vulkaninfo --summary e o suporte da GPU.')
    va = run('vainfo')
    decoders = len(re.findall(r'^\s*VAProfile\w+\s*:\s*VAEntrypointVLD\b', va or '', re.M))
    yield finding('Decodificação VA-API', True if decoders else None, f'Perfis anunciados {decoders}',
                  'API opcional, sessão ou driver sem suporte.', 'Confira vainfo e o driver da geração da GPU.')
