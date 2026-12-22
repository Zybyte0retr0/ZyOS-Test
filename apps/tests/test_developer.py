"""Testes independentes do host. A janela pode ser testada sem sessão Plasma."""
import os
from pathlib import Path
import subprocess as sp
import sys
import tempfile
import unittest

sys.dont_write_bytecode = True
SRC = Path(__file__).resolve().parents[1] / 'overlay/usr/lib/zyos-dev'
sys.path.insert(0, str(SRC))
import backend


class Developer(unittest.TestCase):
    def cli(self, *args):
        return sp.run([sys.executable, '-I', SRC / 'backend.py', *args],
                      text=True, capture_output=True, timeout=30)

    def test_cli(self):
        self.assertIn('ZyOS', self.cli('--version').stdout)
        self.assertIn('rustc', self.cli('dev', 'list').stdout)
        self.assertIn('python3', self.cli('dev', 'status').stdout)
        self.assertNotEqual(self.cli('dev', 'install', '--allow-unauthenticated').returncode, 0)
        self.assertNotEqual(self.cli('dev', 'remove', 'python;echo').returncode, 0)
        self.assertNotEqual(self.cli('dev', 'install').returncode, 0)
        self.assertIn('indisponível', backend.probe('zyos-no-such-tool'))

    def test_qt(self):
        os.environ['QT_QPA_PLATFORM'] = 'offscreen'
        from center import QApplication, Center, repository, inspect_project
        with tempfile.TemporaryDirectory() as folder:
            tmp = Path(folder)
            os.environ['XDG_CONFIG_HOME'] = folder
            app = QApplication([])
            window = Center()
            window.show()
            app.processEvents()
            window.job.waitForFinished(20000)
            window.run('/usr/bin/printf', 'CEZBYTE')
            self.assertTrue(window.job.waitForFinished(5000))
            self.assertIn('CEZBYTE', window.log.toPlainText())
            self.assertEqual(window.pages.count(), 5)
            for index in range(5):
                window.nav.setCurrentRow(index)
                self.assertEqual(window.pages.currentIndex(), index)
            path = tmp / 'package.json'
            path.write_text('{"dependencies":{"example":"https://secret"}}')
            (tmp / 'app.py').touch()
            (tmp / 'requirements.txt').symlink_to(path)
            window.select(tmp)
            self.assertEqual(window.project, tmp)
            self.assertIn('Python', inspect_project(tmp))
            self.assertIn('example', inspect_project(tmp))
            self.assertNotIn('secret', inspect_project(tmp))
            for bad in ['-x', 'file:///etc', 'https://me:pwd@site/a', 'ssh://git/path',
                        'https://host/a?k=secret', 'ext::sh']:
                self.assertRaises(ValueError, repository, bad)
            self.assertTrue(repository('https://github.com/Zybyte0retr0/ZyOS-Test'))
            window.close()


if __name__ == '__main__':
    unittest.main()
