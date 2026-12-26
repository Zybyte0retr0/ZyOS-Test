"""Cenários sintéticos sem acesso a dispositivos ou à rede do host."""
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'apps/overlay/usr/lib/zyos-dev'))
import connectivity
import devices
import diagnostics


class Devices(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name)
        for module, name in ((devices, 'SYS'), (devices, 'PROC'), (devices, 'UDEV'),
                             (connectivity, 'BLUETOOTH')):
            context = patch.object(module, name, self.base / name)
            context.start()
            self.addCleanup(context.stop)

    def fixture(self, filename, data):
        path = self.base / filename
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(data)
        return path

    def report(self, section, commands):
        def probe(*args):
            return commands.get(args, commands.get(args[0]))
        with patch.object(devices, 'run', side_effect=probe), \
                patch.object(connectivity, 'run', side_effect=probe):
            data = diagnostics.collect([section])
        self.assertNotIn('PRIVADO', json.dumps(data))
        self.assertNotIn('192.0.2.1', diagnostics.render(data, 'text'))
        rows = {row['check']: row for row in data['checks']}
        self.assertNotIn('Leitura', rows)
        return rows

    def test_ivy_bridge_and_battery(self):
        self.fixture('PROC/cpuinfo', 'flags : avx sse4_2\nflags : avx sse4_2\n')
        for name, value in [('type', 'Battery'), ('status', 'Discharging'),
                            ('time_to_empty_now', '3630'), ('capacity', '75')]:
            self.fixture('SYS/class/power_supply/BAT0/' + name, value)
        self.fixture('SYS/class/input/event0/dev', '13:64')
        self.fixture('PROC/acpi/button/lid/LID0/state', 'state:    open')
        self.fixture('UDEV/c13:64', 'E:NAME=PRIVADO\nE:ID_INPUT_TOUCHPAD=1\n')
        rows = self.report('hardware', {'busctl': 's "power-saver"', 'journalctl': 'PRIVADO'})
        self.assertEqual(rows['Instruções comuns da CPU']['evidence'], 'AVX sim · AVX2 não · FMA não · BMI2 não')
        self.assertEqual(rows['Instruções comuns da CPU']['state'], 'ok')
        self.assertEqual(rows['Touchpad']['state'], 'ok')
        self.assertIn('60 min', rows['Bateria 1']['evidence'])
        self.assertIn('75%', rows['Bateria 1']['evidence'])
        self.assertEqual(rows['Perfil de energia']['evidence'], 'economy')
        self.assertEqual(rows['Tampa ACPI']['evidence'], 'aberta')
        self.assertEqual(rows['Avisos de firmware']['state'], 'verificar')

    def test_partial_cpu_support_and_bad_sensor(self):
        self.fixture('PROC/cpuinfo', 'flags : avx avx2\nflags : avx\n')
        self.fixture('SYS/class/thermal/thermal_zone0/temp', 'PRIVADO')
        self.fixture('SYS/class/power_supply/device/type', 'Battery')
        self.fixture('SYS/class/power_supply/device/scope', 'Device')
        rows = self.report('hardware', {'busctl': 'PRIVADO'})
        self.assertIn('AVX2 não', rows['Instruções comuns da CPU']['evidence'])
        self.assertEqual(rows['Sensores térmicos']['state'], 'indisponível')
        self.assertNotIn('Bateria 1', rows)

    def test_graphics(self):
        for card, name in [(0, 'i915'), (1, 'PRIVADO')]:
            path = self.base / f'SYS/class/drm/card{card}/device/driver'
            path.parent.mkdir(parents=True)
            path.symlink_to('/drivers/' + name)
        self.fixture('SYS/class/drm/card0-HDMI-A-1/status', 'connected')
        rows = self.report('graphics', {
            'glxinfo': '  Accelerated: yes\nOpenGL renderer string: Mesa Intel PRIVADO',
            'busctl': r's "PRIVADO\nOpenGL renderer string: llvmpipe\nOpenGL platform interface: EGL\n"',
            'vulkaninfo': 'deviceType = PHYSICAL_DEVICE_TYPE_CPU\ndeviceName = PRIVADO',
            'vainfo': '  VAProfileH264Main : VAEntrypointVLD\nPRIVADO',
        })
        self.assertEqual(rows['Driver DRM']['evidence'], 'i915, outro')
        self.assertIn('HDMI 1', rows['Monitores']['evidence'])
        self.assertEqual(rows['OpenGL (GLX)']['state'], 'ok')
        self.assertEqual(rows['Compositor KWin']['state'], 'verificar')
        self.assertEqual(rows['Interface OpenGL do KWin']['evidence'], 'EGL')
        self.assertEqual(rows['Vulkan']['state'], 'verificar')
        self.assertEqual(rows['Decodificação VA-API']['state'], 'ok')

    def test_network_and_audio(self):
        self.fixture('BLUETOOTH/hci0', '')
        rows = self.report('network', {
            ('nmcli', '-t', '-f', 'STATE', 'general', 'status'): 'connected',
            ('nmcli', '-t', '-f', 'TYPE,STATE', 'device', 'status'):
                'wifi:connected\nethernet:disconnected\nPRIVADO',
            'ip': 'default via 192.0.2.1 dev PRIVADO',
            'getent': '192.0.2.1  STREAM PRIVADO',
            'systemctl': 'active',
            'pactl': '1\tPRIVADO\tPipeWire\n2\tPRIVADO.monitor\tPipeWire',
        })
        for label in ['Wi-Fi', 'Bluetooth', 'PipeWire', 'WirePlumber', 'Resolução de deb.debian.org']:
            self.assertEqual(rows[label]['state'], 'ok')
        self.assertEqual(rows['Ethernet']['state'], 'indisponível')
        self.assertEqual(rows['Entradas de áudio']['evidence'], 'Dispositivos 1')

    def test_unavailable_probes(self):
        for section in ['network', 'graphics', 'hardware']:
            rows = self.report(section, {})
            self.assertTrue(rows)
            self.assertEqual({row['state'] for row in rows.values()}, {'indisponível'})

    def test_power_selection(self):
        self.fixture('systemctl', '#!/bin/sh\nexit "$MANAGER"\n').chmod(0o755)
        self.fixture('powerprofilesctl', '''#!/bin/sh
echo "$*" >>calls
case "$1" in
    list) printf '%s\\n' '  power-saver:' '* balanced:' "$EXTRA" ;;
    set) echo "$2" >active ;;
    get) cat active ;;
esac
''').chmod(0o755)

        def cli(*args, manager='3', extra=''):
            (self.base / 'calls').write_text('')
            return subprocess.run([ROOT / 'linux/overlay/usr/local/bin/zyos-power', *args],
                                  env={'PATH': str(self.base) + ':/usr/bin:/bin',
                                       'MANAGER': manager, 'EXTRA': extra},
                                  text=True, capture_output=True, cwd=self.base, timeout=3)

        self.assertIn('economy', cli().stdout)
        self.assertEqual(cli('economy').returncode, 0)
        self.assertEqual((self.base / 'active').read_text(), 'power-saver\n')
        self.assertEqual(cli('balanced').returncode, 0)
        self.assertEqual(cli('performance').returncode, 1)
        self.assertNotIn('set', (self.base / 'calls').read_text())
        self.assertEqual(cli('performance', extra='  performance:').returncode, 0)
        self.assertEqual(cli('balanced', manager='0').returncode, 1)
        self.assertEqual((self.base / 'calls').read_text(), '')
        self.assertEqual(cli('balanced', manager='1').returncode, 1)
        self.assertEqual((self.base / 'calls').read_text(), '')
        self.assertEqual(cli('balanced', 'performance').returncode, 2)
        self.assertEqual(cli('unknown').returncode, 2)
        self.assertEqual((self.base / 'calls').read_text(), '')


if __name__ == '__main__':
    unittest.main()
