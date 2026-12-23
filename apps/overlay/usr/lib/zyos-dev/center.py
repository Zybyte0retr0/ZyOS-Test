"""Aplicação de sessão do ZyOS Developer Center."""
import codecs
import json
import os
import tomllib
from pathlib import Path
import re
import shutil
import sys
from urllib.parse import urlparse

from PySide6.QtCore import QProcess, QSettings, Qt, QUrl
from PySide6.QtGui import QDesktopServices, QFontDatabase
from PySide6.QtWidgets import (QApplication, QComboBox, QFileDialog, QHBoxLayout,
                               QInputDialog, QLabel, QListWidget, QMainWindow,
                               QMessageBox, QPlainTextEdit, QPushButton, QStackedWidget,
                               QVBoxLayout, QWidget)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from backend import PROFILES


def repository(url):
    """Somente URLs HTTPS, sem credenciais ou parâmetros de consulta."""
    parts = urlparse(url)
    if (parts.scheme != 'https' or not parts.hostname or not parts.path or
            parts.username is not None or parts.params or parts.query or parts.fragment or
            re.search(r'[\s\\\x00-\x1f]', url)):
        raise ValueError('Informe um repositório HTTPS público sem credenciais.')
    return url


def inspect_project(folder):
    files = sorted(path.name for path in folder.iterdir() if path.is_file())
    langs = {'.py': 'Python', '.rs': 'Rust', '.c': 'C', '.cpp': 'C++', '.ts': 'TypeScript',
             '.js': 'JavaScript', '.go': 'Go', '.java': 'Java', '.php': 'PHP', '.html': 'HTML'}
    found = sorted({langs[Path(name).suffix] for name in files if Path(name).suffix in langs})
    lines = [str(folder), 'Linguagens na raiz · ' + (', '.join(found) or 'não identificadas')]
    for name in ['package.json', 'requirements.txt', 'pyproject.toml', 'Cargo.toml', 'go.mod',
                 'Makefile', 'CMakeLists.txt', 'Dockerfile', 'compose.yaml', 'pom.xml']:
        if name in files:
            lines.append('\n' + name)
            path = folder / name
            if not path.is_symlink():
                with path.open('rb') as stream:
                    raw = stream.read(65537)
                if len(raw) > 65536:
                    continue
                try:
                    if name == 'package.json':
                        document = json.loads(raw)
                        for field in ('dependencies', 'devDependencies'):
                            lines.extend(sorted(document.get(field, {}).keys()))
                    elif name == 'Cargo.toml':
                        lines.extend(sorted(tomllib.loads(raw.decode()).get('dependencies', {}).keys()))
                    elif name in ('requirements.txt', 'pyproject.toml'):
                        requirements = (raw.decode().splitlines() if name == 'requirements.txt'
                                        else tomllib.loads(raw.decode()).get('project', {}).get('dependencies', []))
                        for requirement in requirements:
                            match = re.match(r'[\w.-]+', requirement)
                            if match and '://' not in requirement:
                                lines.append(match[0])
                except (ValueError, AttributeError, TypeError, RecursionError):
                    lines.append('Formato não reconhecido.')
    return '\n'.join(lines)


class Center(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle('ZyOS Developer Center')
        self.resize(1020, 670)
        self.settings = QSettings('CEZBYTE', 'DeveloperCenter')
        self.job = QProcess(self)
        self.job.setProcessChannelMode(QProcess.MergedChannels)
        self.job.readyReadStandardOutput.connect(self.read_output)
        self.job.errorOccurred.connect(self.error)
        self.job.finished.connect(self.finish)
        self.cloning = None
        self.project = None
        main = QWidget()
        self.setCentralWidget(main)
        layout = QHBoxLayout(main)
        layout.setContentsMargins(18, 18, 18, 18)
        layout.setSpacing(20)
        side = QVBoxLayout()
        side.addWidget(QLabel('<b>ZYOS</b>  /  CEZBYTE'))
        self.nav = QListWidget()
        self.nav.setFixedWidth(190)
        side.addWidget(self.nav)
        layout.addLayout(side)
        content = QVBoxLayout()
        content.addWidget(QLabel('<h2>Developer Center</h2>'))
        layout.addLayout(content, 1)
        self.pages = QStackedWidget()
        content.addWidget(self.pages)
        self.nav.currentRowChanged.connect(self.pages.setCurrentIndex)
        self.log = QPlainTextEdit()
        self.log.setReadOnly(True)
        self.log.setTextInteractionFlags(Qt.TextSelectableByMouse | Qt.TextSelectableByKeyboard)
        self.log.setMaximumBlockCount(4000)
        self.log.setFont(QFontDatabase.systemFont(QFontDatabase.FixedFont))
        content.addWidget(self.log, 1)
        # Cores só por palette(): seguem CEZBYTE, Noite, Dia ou um tema do usuário.
        self.setStyleSheet("""
          QListWidget { border:2px solid transparent; border-radius:8px; background:transparent; outline:none; }
          QListWidget:focus { border-color:palette(highlight); }
          QListWidget::item { padding:12px 8px; border-radius:7px; }
          QListWidget::item:selected { background:palette(highlight); color:palette(highlighted-text); }
          QPushButton,QComboBox,QLineEdit { min-height:30px; padding:0 6px; }
          QPushButton { border:2px solid palette(mid); border-radius:8px; background:palette(button); color:palette(button-text); }
          QPushButton:hover, QPushButton:focus { border-color:palette(highlight); }
          QPushButton:pressed { background:palette(mid); }
          QPlainTextEdit { background:palette(base); color:palette(text); padding:12px; border:2px solid palette(mid); border-radius:8px; selection-background-color:palette(highlight); selection-color:palette(highlighted-text); }
          QPlainTextEdit:focus { border-color:palette(highlight); }
        """)
        self.page('Visão geral', 'Recursos do computador e versões disponíveis nesta sessão.')
        self.buttons(('Atualizar painel', lambda: self.run('zyos', 'info')),
                     ('Abrir terminal', lambda: self.launch('konsole')),
                     ('Histórico APT', lambda: self.run('tail', '-n', '80', '/var/log/apt/history.log')))
        self.page('Projetos', 'Escolha um projeto de confiança. O painel só lê arquivos da raiz.')
        self.recent = QComboBox()
        self.recent.setSizeAdjustPolicy(QComboBox.AdjustToMinimumContentsLengthWithIcon)
        self.recent.addItems(self.settings.value('recent', [], type=list))
        self.recent.activated.connect(lambda _: self.select(Path(self.recent.currentText())))
        self.body.addWidget(self.recent)
        self.buttons(('Abrir pasta', self.open_folder), ('Nova pasta', self.create),
                     ('Clonar via HTTPS', self.clone))
        self.buttons(('Abrir no Kate', lambda: self.open_project('kate')),
                     ('Abrir no Konsole', lambda: self.open_project('konsole')),
                     ('Abrir no Dolphin', lambda: self.open_project('dolphin')))
        self.page('Perfis APT', 'Repositórios do sistema. Confira as dependências e o espaço antes de confirmar no Konsole. Remover pacotes pode afetar outros perfis.')
        self.profile = QComboBox()
        for name, packages in PROFILES.items():
            self.profile.addItem(name + '   ·   ' + packages, name)
        self.body.addWidget(self.profile)
        self.buttons(('Simular', lambda: self.run('zyos', 'dev', 'plan', self.profile.currentData())),
                     ('Instalar', lambda: self.apply('install')), ('Atualizar', lambda: self.apply('upgrade')),
                     ('Remover', lambda: self.apply('remove')))
        self.page('AI Workspace', 'Ollama local opcional. Nenhum modelo é baixado automaticamente. O Codex pode enviar contexto ao provedor e requer conta própria.')
        self.buttons(('Hardware', lambda: self.run('zyos', 'ai', 'status')),
                     ('Modelos', lambda: self.run('zyos', 'ai', 'list')),
                     ('Em uso', lambda: self.ollama('ps')),
                     ('Remover modelo', self.remove_model))
        self.buttons(('Iniciar serviço', lambda: self.terminal('sudo', 'systemctl', 'start', 'ollama.service')),
                     ('Parar serviço', lambda: self.terminal('sudo', 'systemctl', 'stop', 'ollama.service')),
                     ('Logs', lambda: self.run('journalctl', '-u', 'ollama', '-n', '35', '--no-pager')))
        self.buttons(('Guia Codex', lambda: QDesktopServices.openUrl(QUrl('https://github.com/openai/codex'))),
                     ('Guia Ollama', lambda: QDesktopServices.openUrl(QUrl('https://docs.ollama.com/linux'))),
                     ('Codex no projeto', self.codex))
        self.page('Hardware Manager', 'Confira o relatório antes de exportar. Pode conter nomes de dispositivos e dados de rede.')
        self.buttons(('Dispositivos', lambda: self.run('zyos', 'hardware')),
                     ('Drivers', lambda: self.run('zyos', 'drivers')),
                     ('Doctor + DNS', lambda: self.run('zyos', 'doctor')), ('Exportar', self.export))
        self.nav.setCurrentRow(0)
        self.run('zyos', 'info')

    def page(self, name, description):
        self.nav.addItem(name)
        page = QWidget()
        self.body = QVBoxLayout(page)
        self.body.setContentsMargins(0, 0, 0, 8)
        label = QLabel(description)
        label.setWordWrap(True)
        self.body.addWidget(label)
        self.body.setAlignment(Qt.AlignTop)
        self.pages.addWidget(page)

    def buttons(self, *buttons):
        row = QHBoxLayout()
        for name, callback in buttons:
            button = QPushButton(name)
            button.clicked.connect(callback)
            row.addWidget(button)
        self.body.addLayout(row)

    def error(self, code):
        self.statusBar().clearMessage()
        if code == QProcess.FailedToStart:
            self.cloning = None
        self.log.appendPlainText(self.job.errorString())

    def read_output(self):
        self.log.moveCursor(self.log.textCursor().MoveOperation.End)
        self.log.insertPlainText(self.decoder.decode(bytes(self.job.readAllStandardOutput())))
        self.log.ensureCursorVisible()

    def finish(self, code, status):
        self.statusBar().showMessage(str(self.project or ''))
        self.log.appendPlainText(f'\nSaída · {code}')
        target, self.cloning = self.cloning, None
        if target and not code and status == QProcess.NormalExit:
            self.select(target)

    def run(self, *args, clone_to=None):
        if self.job.state() != QProcess.NotRunning:
            self.statusBar().showMessage('Aguarde a operação atual.', 3500)
            return
        self.cloning = clone_to
        self.log.clear()
        self.statusBar().showMessage('Executando ' + args[0] + '…')
        # Um caractere pode chegar dividido entre duas leituras.
        self.decoder = codecs.getincrementaldecoder('utf-8')('replace')
        self.job.start(args[0], list(args[1:]))
        self.job.closeWriteChannel()

    def closeEvent(self, event):
        if self.job.state() != QProcess.NotRunning:
            if self.cloning and QMessageBox.question(
                    self, 'Git', 'Interromper o clone? Pode restar uma pasta incompleta.') != QMessageBox.Yes:
                event.ignore()
                return
            self.job.terminate()
            self.job.waitForFinished(1000)
        event.accept()

    def launch(self, *args):
        ok, _ = QProcess.startDetached(args[0], list(args[1:]))
        if not ok:
            self.log.setPlainText('Não foi possível abrir ' + args[0])

    def terminal(self, *args):
        self.launch('konsole', '--hold', '-e', *args)

    def apply(self, action):
        self.terminal('zyos', 'dev', action, self.profile.currentData())

    def select(self, path):
        if self.job.state() != QProcess.NotRunning:
            self.statusBar().showMessage('Aguarde a operação atual.', 3500)
            return
        try:
            details = inspect_project(path)
        except OSError as error:
            self.log.setPlainText(str(error))
            return
        self.project = path
        self.statusBar().showMessage(str(path))
        self.log.setPlainText(details)
        recent = self.settings.value('recent', [], type=list)
        recent = [str(path)] + [item for item in recent if item != str(path)][:9]
        self.settings.setValue('recent', recent)
        self.recent.clear()
        self.recent.addItems(recent)

    def open_folder(self):
        folder = QFileDialog.getExistingDirectory(self, 'Abrir projeto')
        if folder:
            self.select(Path(folder))

    def target(self):
        folder = QFileDialog.getExistingDirectory(self, 'Pasta de destino')
        if not folder:
            return
        name, ok = QInputDialog.getText(self, 'Projeto', 'Nome da nova pasta')
        if ok and name and name not in ('.', '..') and '/' not in name:
            return Path(folder) / name

    def create(self):
        path = self.target()
        if path:
            try:
                path.mkdir()
                self.select(path)
            except OSError as error:
                self.log.setPlainText(str(error))

    def clone(self):
        url, ok = QInputDialog.getText(self, 'Git', 'URL HTTPS pública')
        if not ok:
            return
        try:
            url = repository(url)
        except ValueError as error:
            self.log.setPlainText(str(error))
            return
        path = self.target()
        if path and not path.exists():
            self.run('env', 'GIT_TERMINAL_PROMPT=0', 'git', '-c', 'core.hooksPath=/dev/null',
                     'clone', '--progress', '--', url, str(path), clone_to=path)
        elif path:
            self.log.setPlainText('O destino já existe.')

    def open_project(self, command):
        if not self.project:
            self.log.setPlainText('Abra um projeto primeiro.')
        elif command == 'konsole':
            self.launch(command, '--workdir', str(self.project))
        else:
            self.launch(command, str(self.project))

    def ollama(self, *args):
        self.run('env', 'OLLAMA_HOST=127.0.0.1:11434', 'ollama', *args)

    def remove_model(self):
        name, ok = QInputDialog.getText(self, 'Remover modelo local', 'Digite o nome exato para confirmar a remoção')
        if ok and re.fullmatch(r'[a-zA-Z0-9][\w./:-]*', name):
            self.ollama('rm', name)

    def codex(self):
        if not self.project or not shutil.which('codex'):
            self.log.setPlainText('Abra um projeto e instale o Codex pelo guia oficial.')
            return
        mode, ok = QInputDialog.getItem(self, 'Codex · ' + str(self.project), 'Permissão para comandos',
                                        ['read-only', 'workspace-write'], 0, False)
        if ok:
            self.launch('konsole', '--workdir', str(self.project), '-e', 'codex',
                        '--sandbox', mode, '--ask-for-approval', 'on-request')

    def export(self):
        name, _ = QFileDialog.getSaveFileName(self, 'Salvar conteúdo do painel', 'zyos.txt')
        if name:
            try:
                # O diálogo já pediu confirmação para substituir.
                with open(name, 'w', encoding='utf-8') as report:
                    os.fchmod(report.fileno(), 0o600)
                    report.write(self.log.toPlainText())
            except OSError as error:
                QMessageBox.warning(self, 'Exportar', str(error))


if __name__ == '__main__':
    if os.geteuid() == 0:
        sys.exit('Execute o Developer Center em uma sessão de usuário comum.')
    app = QApplication(sys.argv)
    app.setDesktopFileName('zyos-developer')
    window = Center()
    window.show()
    sys.exit(app.exec())
