"""Ensaio local descartável. Com --kde, usa Dolphin real em D-Bus e Qt isolados."""
import argparse
from contextlib import contextmanager
import hashlib
import json
import os
from pathlib import Path
import platform
import re
import shutil
import statistics
import subprocess as sp
import tempfile
from time import monotonic, process_time, sleep
import zipfile

SIZES = (100, 1000, 10000, 50000)


def check(ok, message):
    if not ok:
        raise RuntimeError(message)


def sha256(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def manifest(folder):
    return {p.name: sha256(p) for p in folder.iterdir()}


def verify(folder, expected):
    check(manifest(folder) == expected, f'Nomes ou conteúdo divergentes em {folder}')


def seed(folder, count):
    folder.mkdir()
    expected = {}
    for i in range(count):
        path = folder / f'item-{i:05d}.txt'
        data = f'ZyOS · {i:05d}\n'.encode()
        path.write_bytes(data)
        expected[path.name] = hashlib.sha256(data).hexdigest()
    return expected


def operations(folder, expected):
    dest = folder.parent / 'cópias'
    shutil.copytree(folder, dest)
    verify(dest, expected)
    name = next(iter(expected))
    path = (dest / name).rename(dest / 'arquivo com espaço.txt')
    moved = path.rename(folder.parent / path.name)
    check(not path.exists() and sha256(moved) == expected[name], 'Falha na movimentação')
    with zipfile.ZipFile(folder.parent / 'teste.zip', 'w', zipfile.ZIP_DEFLATED) as archive:
        archive.write(moved, name)
    with zipfile.ZipFile(folder.parent / 'teste.zip') as archive:
        archive.extract(name, dest)
    moved.unlink()
    check(not moved.exists(), 'Falha na exclusão')
    verify(dest, expected)
    verify(folder, expected)


def scan(folder, expected):
    entries = []
    cpu = process_time()
    start = monotonic()
    with os.scandir(folder) as items:
        for item in items:
            entries.append((item.name, item.stat().st_blocks))
            if len(entries) == 1:
                first = monotonic()
    entries.sort()
    end = monotonic()
    elapsed_cpu = process_time() - cpu
    check([name for name, blocks in entries] == sorted(expected), 'Listagem incompleta')
    return dict(first_entry_ms=(first-start)*1000, sorted_ms=(end-start)*1000,
                cpu_ms=elapsed_cpu*1000, allocated_bytes=sum(n for _, n in entries)*512)


def summarize(samples):
    result = {}
    for key in samples[0]:
        values = [item[key] for item in samples]
        result[key] = dict(n=len(values), median=statistics.median(values),
                           min=min(values), max=max(values), sd=statistics.pstdev(values))
    return result


def measure(run, repeats):
    first = run()
    warmed = [run() for _ in range(repeats)]
    return dict(first=first, warm=summarize(warmed), samples=warmed)


def wait_for(predicate, message, timeout=15):
    limit = monotonic() + timeout
    while monotonic() < limit:
        if predicate():
            return
        sleep(.01)
    raise TimeoutError(message)


@contextmanager
def kde_session(home):
    # Sem DISPLAY, sockets da sessão corrente, área de transferência ou XDG do usuário.
    from PyQt6.QtCore import QCoreApplication
    from PyQt6.QtDBus import QDBusConnection

    runtime = home / 'runtime'
    runtime.mkdir(mode=0o700)
    (home / '.config').mkdir()
    config = Path('/etc/skel/.config/dolphinrc')
    if config.exists():
        shutil.copy(config, home / '.config')
    env = dict(HOME=str(home), XDG_RUNTIME_DIR=str(runtime), LANG='C.UTF-8',
               PATH='/usr/local/bin:/usr/bin:/bin', QT_QPA_PLATFORM='offscreen',
               TMPDIR=str(runtime), XDG_MENU_PREFIX='plasma-')
    app = QCoreApplication(['files'])
    with sp.Popen(['dbus-daemon', '--session', '--nofork', '--print-address=1'],
                  cwd=home, env=env, stdout=sp.PIPE, text=True) as daemon:
        try:
            address = daemon.stdout.readline().strip()
            check(address, 'Sem endereço do barramento privado')
            env['DBUS_SESSION_BUS_ADDRESS'] = address
            bus = QDBusConnection.connectToBus(address, 'zyos-files')
            check(bus.isConnected(), 'D-Bus privado indisponível')
            yield bus, env
        finally:
            QDBusConnection.disconnectFromBus('zyos-files')
            daemon.terminate()


class Window:
    path = '/dolphin/Dolphin_1'

    def __init__(self, bus, process):
        self.bus = bus
        self.process = process
        self.service = f'org.kde.dolphin-{process.pid}'
        self.max_call_ms = 0

    def call(self, method, *args, interface='org.kde.KMainWindow', path=None):
        from PyQt6.QtDBus import QDBusMessage
        message = QDBusMessage.createMethodCall(self.service, path or self.path, interface, method)
        message.setArguments(list(args))
        start = monotonic()
        response = self.bus.call(message, timeout=10000)
        self.max_call_ms = max(self.max_call_ms, (monotonic()-start)*1000)
        if response.type() == QDBusMessage.MessageType.ErrorMessage:
            raise RuntimeError(f'{method}: {response.errorMessage()}')
        return response.arguments()[0]

    def prop(self, interface, key, path=None):
        return self.call('Get', interface, key, interface='org.freedesktop.DBus.Properties', path=path)

    def opened(self, url):
        return self.call('isUrlOpen', url, interface='org.kde.dolphin.MainWindow')

    def trigger(self, action):
        check(self.call('activateAction', action), f'Ação não disponível: {action}')

    def ready(self, folder):
        check(self.process.poll() is None, 'Dolphin encerrou durante a abertura')
        if not self.bus.interface().isServiceRegistered(self.service).value():
            return False
        try:
            visible = self.prop('org.qtproject.Qt.QWidget', 'visible')
        except RuntimeError:
            # O serviço pode aparecer antes do registro da janela.
            return False
        return visible and self.opened(folder.as_uri()) and self.call('actionIsEnabled', 'edit_select_all')

    def copy_count(self):
        self.trigger('edit_select_all')
        self.trigger('edit_copy')
        label = self.prop('org.qtproject.Qt.QAction', 'text', self.path + '/actions/edit_paste')
        return int(''.join(re.findall(r'\d', label)) or 0)


@contextmanager
def dolphin(session, folder):
    bus, env = session
    with sp.Popen(['dolphin', '--new-window', folder], env=env, cwd=env['HOME']) as child:
        window = Window(bus, child)
        try:
            wait_for(lambda: window.ready(folder), 'Janela sem resposta ou pasta incorreta')
            yield window
            window.trigger('file_quit')
            check(child.wait(timeout=10) == 0, 'Erro ao fechar o Dolphin')
        finally:
            if child.poll() is None:
                child.kill()


def listing(session, folder, count):
    start = monotonic()
    with dolphin(session, folder) as window:
        first = None

        def complete():
            nonlocal first
            selected = window.copy_count()
            if selected and first is None:
                first = monotonic()
            return selected == count and not window.call('actionIsEnabled', 'stop')

        wait_for(complete, f'Não foi possível selecionar os {count} itens', timeout=60)
        end = monotonic()
        proc = Path(f'/proc/{window.process.pid}')
        ticks = (proc / 'stat').read_text().split()
        rss = int((proc / 'statm').read_text().split()[1])
        io = dict(line.split(': ') for line in (proc / 'io').read_text().splitlines())
        sample = dict(first_copy_ms=(first-start)*1000, full_copy_ms=(end-start)*1000,
                      max_call_ms=window.max_call_ms, rss_mib=rss*os.sysconf('SC_PAGE_SIZE')/2**20,
                      cpu_ms=sum(map(int, ticks[13:15]))*1000/os.sysconf('SC_CLK_TCK'),
                      read_bytes=int(io['read_bytes']), write_bytes=int(io['write_bytes']))
    sample['close_ms'] = (monotonic()-end)*1000
    return sample


def kde_operations(session, home):
    _, env = session
    for action in ('edit_copy', 'edit_cut'):
        folder = home / action
        folder.mkdir()
        src = folder / (action + '.bin')
        dst = home / src.name
        src.write_bytes(bytes(range(256))*1024)
        digest = sha256(src)
        with dolphin(session, folder) as window:
            window.trigger('edit_select_all')
            window.trigger(action)
            window.trigger('go_up')
            wait_for(lambda: window.opened(home.as_uri()+'/') and
                     window.call('actionIsEnabled', 'edit_paste'), 'Colagem indisponível')
            window.trigger('edit_paste')
            wait_for(lambda: dst.is_file() and sha256(dst) == digest, 'Colagem incompleta')
            window.trigger('go_back')
            wait_for(lambda: window.opened(folder.as_uri()), 'Falha no histórico')
        if action == 'edit_copy':
            check(sha256(src) == digest, 'Origem alterada na cópia')
        else:
            check(not src.exists(), 'Recorte incompleto')

    duplicate = home / 'duplicado.bin'
    conflict = home / 'conflito.bin'
    conflict.write_bytes(b'preservar')
    cmd = ['kioclient', '--noninteractive']
    sp.run([*cmd, 'copy', dst, duplicate], env=env, check=True, timeout=15)
    check(sha256(duplicate) == digest, 'Duplicação incompleta')
    result = sp.run([*cmd, 'copy', dst, conflict], env=env, timeout=15, capture_output=True)
    check(result.returncode and b'already exists' in result.stderr and
          conflict.read_bytes() == b'preservar', 'Conflito não preservou o destino')
    sp.run([*cmd, 'move', duplicate, 'trash:/'], env=env, check=True, timeout=15)
    trashed = home / '.local/share/Trash/files' / duplicate.name
    check(not duplicate.exists() and sha256(trashed) == digest, 'Lixeira inconsistente')
    sp.run(['ktrash6', '--restore', 'trash:/0-' + duplicate.name], env=env, check=True, timeout=15)
    check(not trashed.exists() and sha256(duplicate) == digest, 'Restauração incompleta')


def thumbnails(session, home):
    from PyQt6.QtGui import QImage
    folder = home / 'imagens'
    folder.mkdir()
    image = QImage(4096, 2048, QImage.Format.Format_RGB32)
    image.fill(0x1177aa)
    source = folder / 'imagem.png'
    check(image.save(str(source)), 'Erro ao gerar PNG')
    damaged = folder / 'danificada.png'
    partial = folder / 'incompleta.png.part'
    damaged.write_bytes(b'invalid')
    partial.write_bytes(source.read_bytes()[:32])
    cache = home / '.cache/thumbnails'
    # O KIO 6.13 cria a subpasta de tamanho, mas requer o diretório pai.
    cache.mkdir(mode=0o700, parents=True, exist_ok=True)

    def preview(path):
        for thumb in cache.glob('*/*.png'):
            item = QImage(str(thumb))
            if item.text('Thumb::URI') == path.as_uri() and 0 < item.width() < image.width():
                return thumb

    with dolphin(session, folder):
        wait_for(lambda: preview(source), 'Sem miniatura da imagem grande')
    thumb = preview(source)
    before = thumb.stat().st_mtime_ns, sha256(thumb)
    second = folder / 'segunda.png'
    shutil.copyfile(source, second)
    with dolphin(session, folder):
        wait_for(lambda: preview(second), 'Sem miniatura na reabertura')
    check(before == (thumb.stat().st_mtime_ns, sha256(thumb)), 'Miniatura válida regravada')
    check(not preview(damaged) and not preview(partial), 'Miniatura de imagem inválida')


def benchmark(home, repeats, session=None):
    for count in SIZES:
        with tempfile.TemporaryDirectory(dir=home) as case:
            folder = Path(case) / str(count)
            expected = seed(folder, count)
            result = dict(count=count, filesystem=measure(lambda: scan(folder, expected), repeats))
            if session:
                result['dolphin'] = measure(lambda: listing(session, folder, count), repeats)
            operations(folder, expected)
            print(json.dumps(dict(result, sha256_verified=count)), flush=True)
    if session:
        kde_operations(session, home)
        thumbnails(session, home)
        print(json.dumps(dict(clipboard=True, history=True, kio=True, thumbnails=True)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--kde', action='store_true')
    parser.add_argument('--repeats', type=int, default=10)
    args = parser.parse_args()
    if args.repeats < 1 or (args.kde and os.geteuid() == 0):
        parser.error('Use pelo menos uma repetição e execute o KDE como usuário comum')
    os.umask(0o077)
    with tempfile.TemporaryDirectory(prefix='zyos-files-') as directory:
        home = Path(directory).resolve()
        print(json.dumps(dict(kernel=platform.release(), arch=platform.machine(),
                              fs=sp.check_output(['stat', '-f', '-c', '%T', home], text=True).strip(),
                              repeats=args.repeats, kde=args.kde)), flush=True)
        if args.kde:
            with kde_session(home) as session:
                benchmark(home, args.repeats, session)
        else:
            benchmark(home, args.repeats)


if __name__ == '__main__':
    main()
