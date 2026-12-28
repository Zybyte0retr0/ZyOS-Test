"""Rede, Bluetooth e áudio. Nunca exporte endereços, SSIDs ou nomes de perfis."""
import ipaddress
from pathlib import Path

from diagnostics import finding, run

BLUETOOTH = Path('/sys/class/bluetooth')


def service(unit, user=False):
    scope = ('--user',) if user else ()
    state = run('systemctl', *scope, 'show', '--property=ActiveState', '--value', unit + '.service')
    return {'active': True, 'inactive': False, 'failed': False}.get(state)


def audio():
    for unit, label in [('pipewire', 'PipeWire'), ('wireplumber', 'WirePlumber'),
                        ('pipewire-pulse', 'PipeWire Pulse')]:
        active = service(unit, user=True)
        yield finding(label, active, 'Ativo' if active else 'Inativo' if active is False else 'Sem leitura',
                      'Sessão de usuário ausente, serviço sob demanda ou falha de inicialização.',
                      'Confira systemctl --user status ' + unit + ' e wpctl status.',
                      'info' if unit == 'pipewire-pulse' else 'aviso')
    # Evite ativar o servidor Pulse durante a coleta.
    if active:
        for kind, label in [('sinks', 'Saídas de áudio'), ('sources', 'Entradas de áudio')]:
            data = run('pactl', 'list', 'short', kind)
            rows = [line.split('\t') for line in (data or '').splitlines()]
            count = sum(len(row) >= 3 and row[0].isdigit()
                        and row[1] != 'auto_null' and not row[1].endswith('.monitor') for row in rows)
            yield finding(label, True if count else None, f'Dispositivos {count}',
                          'Sem dispositivo utilizável confirmado.', 'Confira os perfis de áudio no Plasma.')


def network(*, dns=False):
    state = run('nmcli', '-t', '-f', 'STATE', 'general', 'status')
    connected = {'connected', 'connected (local only)', 'connected (site only)'}
    known = connected | {'asleep', 'disconnected', 'connecting', 'disconnecting'}
    yield finding('NetworkManager', state in connected if state in known else None,
                  state if state in known else 'Sem leitura',
                  'Rede desconectada ou serviço indisponível.', 'Confira a conexão pelo Plasma ou nmcli.')
    # Apenas tipo e estado. A consulta de status não solicita varredura de redes.
    devices = run('nmcli', '-t', '-f', 'TYPE,STATE', 'device', 'status')
    for kind, label in [('ethernet', 'Ethernet'), ('wifi', 'Wi-Fi')]:
        states = [line.partition(':')[2] for line in (devices or '').splitlines()
                  if line.partition(':')[0] == kind]
        up = sum(value in ('connected', 'connected (externally)') for value in states)
        yield finding(label, True if up else None, f'Interfaces {len(states)} · conectadas {up}',
                      'Interface opcional ausente, inativa ou sem conexão.',
                      'Confira o cabo, rádio, driver e firmware do adaptador.')

    routes = [run('ip', version, 'route', 'show', 'default') for version in ('-4', '-6')]
    counts = [sum(line.startswith('default ') for line in data.splitlines()) if data is not None
              else None for data in routes]
    yield finding('Rota padrão', True if any(counts) else None if None in counts else False,
                  ' · '.join(f'IPv{version} {count if count is not None else "?"}'
                             for version, count in zip((4, 6), counts)),
                  'Rota ausente, rede local ou tabela alternativa.', 'Confira DHCP, VPN e as rotas do sistema.')
    if dns and any(counts):
        result = run('getent', 'ahosts', 'deb.debian.org')
        resolved = False
        for line in (result or '').splitlines():
            try:
                ipaddress.ip_address(line.partition(' ')[0])
            except ValueError:
                continue
            resolved = True
            break
        yield finding('Resolução de deb.debian.org', resolved if result is not None else None,
                      'Nome resolvido' if resolved else 'Resolução não confirmada',
                      'Falha de resolução, restrição local ou consulta indisponível.',
                      'Confira o DNS do NetworkManager. A resolução pode usar cache local.')

    adapters = sum(1 for _ in BLUETOOTH.glob('hci[0-9]*'))
    bluez = service('bluetooth') if adapters else None
    yield finding('Bluetooth', bluez, f'Controladores {adapters} · BlueZ ' +
                  ('ativo' if bluez else 'inativo' if bluez is False else 'não confirmado'),
                  'Controlador ausente, rádio desligado ou serviço indisponível.',
                  'Confira rfkill e o serviço bluetooth.')
    yield from audio()
