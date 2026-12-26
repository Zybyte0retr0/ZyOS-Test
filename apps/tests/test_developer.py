"""Testes independentes do host. A janela pode ser testada sem sessão Plasma."""
import os
from pathlib import Path
import subprocess as sp
import sys
import tempfile
import unittest
from unittest.mock import patch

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
        self.assertRegex(self.cli('dev', 'status').stdout, r'(?m)^python3 +Python 3\.')
        for release, expected in [({'ID': 'zyos', 'VERSION_ID': '9.8'}, 'ZyOS 9.8'),
                                  ({'ID': 'debian', 'VERSION_ID': '13'}, 'ZyOS versão não identificada')]:
            with patch('platform.freedesktop_os_release', return_value=release):
                self.assertEqual(backend.version(), expected)
        with patch('subprocess.run') as run, patch.object(sys, 'argv', ['zyos', 'update']):
            backend.main()
        self.assertEqual([call.args[0] for call in run.call_args_list],
                         [['sudo', 'apt-get', 'update', '--error-on=any'], ['sudo', 'apt-get', 'upgrade', '--with-new-pkgs']])
        self.assertNotEqual(self.cli('dev', 'install', '--allow-unauthenticated').returncode, 0)
        self.assertNotEqual(self.cli('dev', 'remove', 'python;echo').returncode, 0)
        self.assertNotEqual(self.cli('dev', 'install').returncode, 0)
        self.assertIn('indisponível', backend.probe('zyos-no-such-tool'))

    def test_failed_index_update_stops_upgrade(self):
        with patch('subprocess.run', side_effect=sp.CalledProcessError(100, 'apt-get')) as run, \
                patch.object(sys, 'argv', ['zyos', 'update']):
            with self.assertRaises(sp.CalledProcessError):
                backend.main()
        run.assert_called_once_with(['sudo', 'apt-get', 'update', '--error-on=any'], check=True)

    def test_boot_report(self):
        with patch.object(Path, 'read_text', return_value='quiet boot=live splash'), \
                patch.object(backend, 'installed') as query:
            self.assertIn('Live', backend.boot_report())
            query.assert_not_called()
        for efi, package in [(True, 'grub-efi-amd64'), (False, 'grub-pc')]:
            with patch.object(Path, 'read_text', return_value='root=UUID=test'), \
                    patch.object(Path, 'is_dir', return_value=efi), \
                    patch.object(backend, 'installed', return_value=False) as query:
                self.assertIn('Atualizações', backend.boot_report())
                query.assert_called_once_with(package)
                query.return_value = True
                self.assertIn(package + ' instalado', backend.boot_report())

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
            target = tmp / 'relatorio.txt'
            target.write_text('anterior')
            with patch('center.QFileDialog.getSaveFileName', return_value=(str(target), '')):
                window.export()
            self.assertIn('CEZBYTE', target.read_text())
            with patch('center.QFileDialog.getSaveFileName', return_value=(str(tmp / 'sem/x.txt'), '')), \
                    patch('center.QMessageBox.warning') as warning:
                window.export()
            self.assertEqual(warning.call_count, 1)
            self.assertIn('CEZBYTE', window.log.toPlainText())
            target.unlink()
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
