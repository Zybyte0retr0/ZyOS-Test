import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

BACKEND = Path(__file__).resolve().parents[1] / 'overlay/usr/lib/zyos-dev/backend.py'


class Doctor(unittest.TestCase):
    def cli(self, *args):
        return subprocess.run([sys.executable, '-I', BACKEND, 'doctor', *args],
                              timeout=90, capture_output=True, text=True)

    def test_private_report(self):
        with TemporaryDirectory() as folder:
            report = Path(folder) / 'report'
            command = self.cli('--report', '--output', report)
            self.assertEqual(command.returncode, 0, command.stderr)
            self.assertEqual(report.stat().st_mode & 0o777, 0o600)
            data = json.loads(report.read_text())
            groups = {'hardware', 'graphics', 'network', 'boot', 'storage', 'session', 'auth', 'performance'}
            self.assertEqual({row['section'] for row in data['checks']}, groups)
            self.assertNotIn('Resolução de deb.debian.org', report.read_text())
            self.assertIn('Motion · bloqueio', report.read_text())
            self.assertIn('H.264 VA-API', report.read_text())
            self.assertNotEqual(self.cli('--auth', '--output', report).returncode, 0)
            self.assertEqual(data, json.loads(report.read_text()))

    def test_motion_sections(self):
        result = self.cli('--video', '--power', '--motion', '--format', 'json')
        self.assertEqual(result.returncode, 0, result.stderr)
        data = json.loads(result.stdout)
        self.assertEqual({row['section'] for row in data['checks']}, {'video', 'power', 'motion'})

    def test_selection(self):
        result = self.cli('--session', '--auth', '--format', 'text')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('[auth]', result.stdout)
        self.assertNotIn('[network]', result.stdout)
        self.assertEqual(self.cli('--invalid-option').returncode, 2)


if __name__ == '__main__':
    unittest.main()
