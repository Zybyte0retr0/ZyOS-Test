"""Cenários sintéticos sem acesso a dispositivos ou à rede do host."""
import json
import os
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
import doctor_motion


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
                patch.object(doctor_motion, 'run', side_effect=probe), \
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

    def test_motion_does_not_export_media_or_configuration(self):
        self.fixture('kscreenlockerrc', '[Greeter]\nWallpaperPlugin=org.cezbyte.motion\n'
                     '[Greeter][Wallpaper][org.cezbyte.motion][General]\nTransition=2\nRate=24\n'
                     'Clip=PRIVADO\nTitle=PRIVADO\n')
        self.fixture('plasma-org.kde.plasma.desktop-appletsrc',
                     '[Containments][1]\nwallpaperplugin=org.cezbyte.motion\n'
                     '[Containments][1][Wallpaper][org.cezbyte.motion][General]\n'
                     'Clip=PRIVADO\nRate=PRIVADO\nTransition=PRIVADO\n'
                     '[Containments][2]\nwallpaperplugin=org.kde.image\n')
        with patch.dict(os.environ, XDG_CONFIG_HOME=str(self.base)):
            rows = self.report('motion', {})
            self.assertIn('cinematográfico · 24 FPS', rows['Motion · bloqueio']['evidence'])
            self.assertIn('modo desconhecido', rows['Motion · desktop']['evidence'])
            self.assertEqual(rows['Reprodução']['state'], 'indisponível')
            self.fixture('kscreenlockerrc', '[Greeter]\nWallpaperPlugin=org.kde.image\n')
            self.assertEqual(self.report('motion', {})['Motion · bloqueio']['evidence'], 'Plugin não selecionado')

    def test_machine_and_kscreen(self):
        self.fixture('PROC/cpuinfo', 'model name : Intel(R) Core(TM) i5-3337U CPU PRIVADO\n')
        self.fixture('PROC/sys/kernel/osrelease', '6.12.122+deb13-amd64-PRIVADO\n')
        self.fixture('SYS/block/sda/size', '625000000')
        self.fixture('SYS/block/sda/queue/rotational', '1')
        self.fixture('SYS/class/drm/card0/device/vendor', '0x8086')
        self.fixture('SYS/class/drm/card0/device/device', '0x0166')
        rows = self.report('hardware', {})
        self.assertEqual(rows['Modelo da CPU']['evidence'], 'Intel Core i5-3337U')
        self.assertEqual(rows['Versão do kernel']['evidence'], '6.12.122+deb13-amd64')
        self.assertEqual(rows['Disco 1']['evidence'], '320.0 GB · rotacional')
        output = {'enabled': True, 'connected': True, 'name': 'PRIVADO', 'currentModeId': '7',
                  'modes': [{'id': '6', 'size': {'width': 1920, 'height': 1080}, 'refreshRate': 120},
                            {'id': '7', 'size': {'width': 1366, 'height': 768}, 'refreshRate': 59.94}]}
        rows = self.report('graphics', {'kscreen-doctor': json.dumps({'outputs': [output]})})
        self.assertEqual(rows['Modos ativos']['evidence'], '1366×768 · 59.94 Hz')
        self.assertIn('HD Graphics 4000', rows['GPU PCI']['evidence'])
        self.assertEqual(self.report('graphics', {'kscreen-doctor': 'PRIVADO'})['Modos ativos']['state'],
                         'indisponível')

    def test_video_requires_decode_profile(self):
        args = {'vainfo': 'VAProfileH264High : VAEntrypointEncSlice\nPRIVADO',
                ('ffmpeg', '-hide_banner', '-decoders'): ' VFS..D h264 PRIVATE\n VFS..D PRIVADO stuff\n',
                ('ffmpeg', '-hide_banner', '-pix_fmts'): 'IO... yuv420p 3 12\nPRIVADO'}
        rows = self.report('video', args)
        self.assertEqual(rows['H.264 VA-API']['state'], 'indisponível')
        self.assertEqual(rows['Decodificadores FFmpeg']['evidence'], 'h264')
        self.assertEqual(rows['Formatos de pixel FFmpeg']['evidence'], 'yuv420p')
        args['vainfo'] += '\nVAProfileH264Main : VAEntrypointVLD'
        rows = self.report('video', args)
        self.assertIn('Main', rows['H.264 VA-API']['evidence'])
        self.assertEqual(rows['Uso efetivo de hardware']['state'], 'indisponível')

    def test_default_network_is_offline(self):
        with patch.object(connectivity, 'run', return_value='default via PRIVADO') as calls:
            list(connectivity.network())
        self.assertNotIn('getent', [cmd.args[0] for cmd in calls.call_args_list])

    def test_rss_is_aggregated(self):
        rows = self.report('performance', {
            'ps': 'baloo_file 1024\nkioworker 1024\nkioworker 2048\nPRIVADO 8\n'})
        self.assertIn('1 MiB', rows['RSS · Baloo']['evidence'])
        self.assertEqual(rows['RSS · KIO']['evidence'], '2 processos · 3 MiB')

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
