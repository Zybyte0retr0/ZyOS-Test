"""Importação local do ZyOS Motion. O bloqueio só recebe mídia já preparada."""
from fractions import Fraction
import json
import math
import os
from pathlib import Path
import selectors
import shutil
import stat
import subprocess
import tempfile
import time
import uuid

MIB = 1024 ** 2
FORMATS = {'.mp4': 'mov', '.mov': 'mov', '.mkv': 'matroska', '.webm': 'matroska',
           '.gif': 'gif', '.apng': 'apng'}
# Height and frame rate ceilings, encoder quality (lower CRF gives better quality).
PROFILES = {'economy': (720, 15, 25), 'balanced': (1080, 30, 22), 'quality': (2160, 60, 19)}


def _check(cancelled):
    if cancelled():
        raise InterruptedError('Importação cancelada.')


def _source(path):
    if 0 in (os.getuid(), os.geteuid()):
        raise ValueError('Execute com sua conta de usuário.')
    path = Path(path)
    if path.suffix.lower() not in FORMATS:
        raise ValueError('Escolha MP4, MOV, WebM, MKV, GIF ou APNG local.')
    stream = os.fdopen(os.open(path, os.O_RDONLY | os.O_NONBLOCK | os.O_NOFOLLOW), 'rb')
    info = os.fstat(stream.fileno())
    if not stat.S_ISREG(info.st_mode) or not info.st_size:
        stream.close()
        raise ValueError('Selecione um arquivo regular com conteúdo.')
    return stream


def _run(stream, args, cancelled, output=None, limit=8 * MIB, timeout=45, notify=None):
    # Keep the input seekable without exposing the pathname or the user's home.
    # Neither decoder has access to the network, sound devices, desktop or GPU.
    _check(cancelled)
    stream.seek(0)
    cmd = ['/usr/bin/prlimit', '--as=2147483648', '--cpu=' + str(timeout),
           '--fsize=' + str(limit), '--core=0', '--',
           '/usr/bin/bwrap', '--unshare-all', '--new-session', '--die-with-parent',
           '--ro-bind', '/usr', '/usr', '--symlink', 'usr/lib', '/lib',
           '--symlink', 'usr/lib64', '/lib64', '--dev', '/dev',
           '--ro-bind', '/etc/alternatives', '/etc/alternatives',
           '--ro-bind', '/etc/ld.so.cache', '/etc/ld.so.cache']
    if output:
        cmd.extend(['--bind', str(output), '/out', '--chdir', '/out'])
    cmd.extend(['--', '/usr/bin/' + args[0], '-loglevel', 'error', '-max_alloc', '134217728',
                '-threads', '2', *args[1:]])
    deadline = time.monotonic() + timeout
    with subprocess.Popen(cmd, stdin=stream, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                          env={'PATH': '/usr/bin', 'OPENBLAS_NUM_THREADS': '1'}) as proc:
        try:
            buf = b''
            with selectors.DefaultSelector() as sel:
                sel.register(proc.stdout, selectors.EVENT_READ)
                while True:
                    _check(cancelled)
                    if time.monotonic() > deadline:
                        raise ValueError('Tempo de processamento excedido. Selecione um trecho menor.')
                    if not sel.select(0.1):
                        continue
                    block = os.read(proc.stdout.fileno(), 4096)
                    if not block:
                        break
                    buf += block
                    if len(buf) > 65536:
                        raise ValueError('Resposta de mídia inválida.')
                    if notify:
                        lines = buf.split(b'\n')
                        buf = lines.pop()
                        for line in lines:
                            if line.startswith(b'out_time_us=') and line[12:].isdigit():
                                notify(int(line[12:]) / 1e6)
            if proc.wait(timeout=3):
                raise ValueError('Mídia incompatível, limite excedido ou isolamento indisponível.')
            return buf
        finally:
            if proc.poll() is None:
                proc.kill()


def _input(source, start=0):
    fmt = FORMATS[Path(source).suffix.lower()]
    # Image sequences have no keyframe index. Decode to the selected offset.
    seek = ['-ss', f'{start:.6f}'] if start else []
    args = ['-protocol_whitelist', 'fd', '-f', fmt, '-fd', '0', '-i', 'fd:']
    return args + seek if fmt in ('apng', 'gif') else seek + args


def _probe(source, stream, cancelled):
    data = json.loads(_run(stream, ['ffprobe', *_input(source), '-select_streams', 'V:0',
                                    '-show_entries', 'stream=width,height,avg_frame_rate,r_frame_rate,'
                                    'duration,codec_name:format=duration', '-of', 'json'], cancelled))
    try:
        track = data['streams'][0]
        width, height = track['width'], track['height']
        rate = track.get('avg_frame_rate')
        if not rate or rate == '0/0':
            rate = track['r_frame_rate']
        fps = float(Fraction(rate))
        duration = float(track.get('duration') or data['format'].get('duration', 0))
        if not duration:
            # APNG often has no indexed duration. Count packet time, not images in RAM.
            stamps = [0]
            _run(stream, ['ffmpeg', '-nostdin', *_input(source), '-map', '0:V:0', '-c:v', 'copy',
                          '-progress', 'pipe:1', '-f', 'null', '-'], cancelled,
                 notify=lambda seconds: stamps.__setitem__(0, seconds))
            duration = stamps[0]
        if not (0 < fps <= 1000 and 0 < duration < math.inf and min(width, height) >= 2):
            raise ValueError('Dimensões, taxa ou duração de vídeo inválidas.')
        return dict(duration=duration, width=width, height=height, fps=fps,
                    codec=track['codec_name'], size=os.fstat(stream.fileno()).st_size)
    except (KeyError, IndexError, ZeroDivisionError, OverflowError) as exc:
        raise ValueError('A mídia não tem uma faixa de vídeo válida.') from exc


def probe(source, cancelled=lambda: False):
    with _source(source) as stream:
        return _probe(source, stream, cancelled)


def _frame(source, stream, seconds, output, height, cancelled):
    if not math.isfinite(seconds) or seconds < 0:
        raise ValueError('Posição inválida.')
    _run(stream, ['ffmpeg', '-nostdin', '-xerror', '-filter_threads', '1',
                  *_input(source, seconds), '-map', '0:V:0', '-map_metadata', '-1',
                  '-an', '-sn', '-dn', '-frames:v', '1', '-vf', _scale(height),
                  '-c:v', 'mjpeg', '-threads', '1', '-q:v', '3', '-update', '1', 'poster.jpg'],
         cancelled, output)
    path = output / 'poster.jpg'
    if not path.is_file() or not stat.S_ISREG(path.lstat().st_mode) or not 0 < path.stat().st_size <= 8*MIB:
        raise ValueError('Não foi possível extrair o quadro solicitado.')
    return path


def preview(source, seconds, cancelled=lambda: False):
    with _source(source) as stream, tempfile.TemporaryDirectory() as tmp:
        return _frame(source, stream, seconds, Path(tmp), 360, cancelled).read_bytes()


def _scale(height):
    width = height * 16 // 9
    return (f"scale='min({width},iw)':'min({height},ih)':"
            "force_original_aspect_ratio=decrease:force_divisible_by=2")


def _automatic():
    try:
        memory = int(Path('/proc/meminfo').read_text().split()[1]) // 1024
        cpu = Path('/proc/cpuinfo').read_text()
        pressure = float(Path('/proc/pressure/memory').read_text().split('avg10=')[1].split()[0])
        battery = any(f.read_text().strip() == 'Discharging'
                      for f in Path('/sys/class/power_supply').glob('BAT*/status'))
        if (battery or memory < 4096 or pressure > 2 or len(os.sched_getaffinity(0)) < 4
                or 'avx2' not in cpu or not any(Path('/dev/dri').glob('renderD*'))):
            return 'economy'
        return 'balanced'
    except (OSError, ValueError, IndexError):
        return 'economy'


def _plan(info, options):
    profile = options.get('profile', 'auto')
    if profile == 'auto':
        profile = _automatic()
    if profile not in PROFILES:
        raise ValueError('Perfil de vídeo desconhecido.')
    height, rate, crf = PROFILES[profile]
    res = options.get('resolution', 'auto')
    fps = options.get('fps', 'auto')
    if res == 'auto':
        screen = int(options.get('screen_height', 1080))
        height = min(height, max(480, screen))
    elif res != 'original':
        if int(res) not in (480, 720, 1080, 1440, 2160):
            raise ValueError('Resolução inválida.')
        height = min(height, int(res))
    if fps not in ('original', 'auto'):
        if int(fps) not in (15, 24, 30, 60):
            raise ValueError('Taxa de quadros inválida.')
        rate = min(rate, int(fps))
    rate = min(rate, info['fps'])
    start = float(options.get('start', 0))
    end = info['duration'] if options.get('end') is None else float(options['end'])
    if not 0 <= start < end <= info['duration'] + .001 or (end - start) * rate < 2:
        raise ValueError('Selecione um trecho válido de pelo menos dois quadros.')
    pixels = min(height, info['height']) * min(height * 16 // 9, info['width'])
    bitrate = max(500_000, round(pixels * rate * .22))
    return start, end - start, height, rate, crf, bitrate


def estimate(info, options):
    _, duration, _, _, _, bitrate = _plan(info, options)
    return math.ceil((duration + 2) * bitrate * 1.05 / 8) + 2 * MIB


def prepare(source, folder, options, progress=lambda n: None, cancelled=lambda: False):
    """Publish only complete clips. Never delete other imports on failure or cancellation."""
    folder = Path(folder)
    entry = folder.lstat()
    if not stat.S_ISDIR(entry.st_mode) or entry.st_uid != os.getuid() or entry.st_mode & 0o077:
        raise ValueError('Diretório de clipes inseguro.')
    with _source(source) as stream:
        info = _probe(source, stream, cancelled)
        start, duration, height, rate, crf, bitrate = _plan(info, options)
        poster = float(options.get('poster', start))
        if not start <= poster <= start + duration:
            raise ValueError('Escolha um quadro dentro do trecho.')
        free = shutil.disk_usage(folder).free
        limit = min(free - max(128 * MIB, free // 10), int(options.get('max_mib', free // MIB)) * MIB)
        if estimate(info, options) > limit:
            raise ValueError('Espaço disponível ou limite de importação insuficiente.')
        progress(0)
        with tempfile.TemporaryDirectory(dir=folder) as tmp:
            work = Path(tmp)
            path = work / 'video.mp4'
            timeout = max(90, min(21600, math.ceil(duration * 15)))

            def update(seconds):
                _check(cancelled)
                if shutil.disk_usage(folder).free < 64 * MIB:
                    raise ValueError('Espaço livre insuficiente.')
                progress(min(95, int(95 * seconds / duration)))

            _run(stream, ['ffmpeg', '-nostdin', '-xerror', '-filter_threads', '1',
                          *_input(source, start), '-t', str(duration), '-map', '0:V:0', '-an', '-sn',
                          '-dn', '-map_metadata', '-1', '-map_chapters', '-1',
                          '-vf', f'fps={rate:.8f},' + _scale(height), '-c:v', 'libx264',
                          '-threads', '2', '-pix_fmt', 'yuv420p', '-preset', 'veryfast', '-crf', str(crf),
                          '-maxrate', str(bitrate), '-bufsize', str(bitrate*2),
                          '-progress', 'pipe:1', 'video.mp4'], cancelled, work, limit, timeout, update)
            if not stat.S_ISREG(path.lstat().st_mode) or path.stat().st_size > limit:
                raise ValueError('Vídeo preparado inválido.')
            with _source(path) as video:
                meta = _probe(path, video, cancelled)
                if meta['duration'] * meta['fps'] < 1.9 or meta['codec'] != 'h264':
                    raise ValueError('Vídeo incompleto.')
                progress(97)
                offset = min(poster - start, max(0, meta['duration'] - 1.5 / meta['fps']))
                image = _frame(path, video, offset, work, height, cancelled)
            if {p.name for p in work.iterdir()} != {'video.mp4', 'poster.jpg'}:
                raise ValueError('Saída de conversão inesperada.')
            meta.update(title=str(options.get('title') or Path(source).stem)[:120],
                        size=meta['size'] + image.stat().st_size, start=start, poster=poster)
            if meta['size'] > limit:
                raise ValueError('Limite de importação excedido.')
            with (work / 'meta.json').open('x') as data:
                json.dump(meta, data, ensure_ascii=False)
            _check(cancelled)
            token = uuid.uuid4().hex + '-v7'
            work.rename(folder / token)
            progress(100)
            return token
