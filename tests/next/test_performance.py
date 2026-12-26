"""Policy and real, isolated compilation. Run unprivileged on Debian with GCC."""
from pathlib import Path
import os
import runpy
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2] / 'linux/overlay/usr/local'
CHECK = runpy.run_path(str(ROOT / 'lib/zyos/performance'))


class Performance(unittest.TestCase):
    def test_capped_concurrency(self):
        workers = CHECK['policy']['workers']
        self.assertEqual(workers(8, 1024, None, None), 1)
        self.assertEqual(workers(8, 32768, 2, 0), 1)
        self.assertEqual(workers(8, 32768, 0, 10), 1)
        self.assertEqual(workers(2, 3000, 0, 0), 2)
        self.assertEqual(workers(4, 8192, None, None), 3)
        self.assertEqual(workers(12, 32768, 0, 0), 8)
        self.assertEqual(workers(1, 32768, 0, 0), 1)

    def test_guard(self):
        if Path('/sys/class/dmi/id/product_name').exists():
            if Path('/sys/class/dmi/id/product_name').read_text().strip() == 'ZyOS-QA':
                self.skipTest('A execução real da VM é iniciada pelo Konsole')
        result = subprocess.run([ROOT / 'lib/zyos/performance'], capture_output=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn(b'ZyOS-QA', result.stderr)

    @unittest.skipIf(os.geteuid() == 0, 'Executar como usuário comum')
    def test_rebuild(self):
        jobs = int(subprocess.check_output([ROOT / 'bin/zyos-build', '--jobs-only']))
        self.assertIn(jobs, range(1, 9))
        with tempfile.TemporaryDirectory() as path:
            results = CHECK['compile_test'](Path(path))
            self.assertGreater(results['make_ms'], 0)
            self.assertGreater(results['zyos_ms'], 0)
            self.assertEqual(len(results['jobs']), 2)


if __name__ == '__main__':
    unittest.main()
