"""Optional local measurements. Never include titles, filenames or raw logs."""
import os
from pathlib import Path
import re
import stat

from diagnostics import finding, run

PLUGIN = 'org.cezbyte.motion'
MODES = ('clássico', 'continuidade', 'cinematográfico', 'contínuo', 'desempenho')
QT = Path('/usr/lib/x86_64-linux-gnu/qt6/plugins/multimedia')


def settings(path):
    """Read only wallpaper groups. Do not expand shell/KConfig expressions."""
    groups = {}
    try:
        with os.fdopen(os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK), 'rb') as fd:
            info = os.fstat(fd.fileno())
            if not stat.S_ISREG(info.st_mode) or info.st_size > 4 * 1024**2:
                return None
            content = fd.read(4 * 1024**2 + 1).decode(errors='replace')
    except FileNotFoundError:
        return groups
    except OSError:
        return None
    group = None
    for raw in content.splitlines():
        line = raw.strip()
        if line.startswith('['):
            group = None
            if re.fullmatch(r'(?:\[Greeter\]|\[Containments\]\[\d+\])'
                            r'(?:\[Wallpaper\]\[org\.cezbyte\.motion\]\[General\])?', line):
                group = groups.setdefault(line, {})
        elif group is not None:
            key, _, value = line.partition('=')
            if key in {'wallpaperplugin', 'WallpaperPlugin', 'Rate', 'Transition', 'Clip', 'Economy'}:
                group[key] = value
    return groups


def motion():
    folder = Path(os.getenv('XDG_CONFIG_HOME') or Path.home() / '.config')
    for surface, file, key in (('bloqueio', 'kscreenlockerrc', 'WallpaperPlugin'),
                               ('desktop', 'plasma-org.kde.plasma.desktop-appletsrc', 'wallpaperplugin')):
        groups = settings(folder / file)
        if groups is None:
            yield finding('Motion · ' + surface, None, 'Sem leitura', 'Configuração inacessível.',
                          'Execute como o usuário da sessão Plasma.')
            continue
        active = []
        for group, fields in groups.items():
            if fields.get(key) != PLUGIN:
                continue
            config = groups.get(group + '[Wallpaper][' + PLUGIN + '][General]', {})
            mode = config.get('Transition', '0')
            label = MODES[int(mode)] if mode in ('0', '1', '2', '3', '4') else 'modo desconhecido'
            fps = config.get('Rate', '15')
            rate = fps + ' FPS' if fps in ('15', '24', '30', '60') else 'taxa automática ou personalizada'
            battery = 'economia' if config.get('Economy', 'true') == 'true' else 'manual'
            media = 'seleção registrada' if config.get('Clip') else 'sem seleção'
            active.append(' · '.join((label, rate, battery, media)))
        yield finding('Motion · ' + surface, True,
                      ' / '.join(sorted(set(active))) if active else 'Plugin não selecionado', '', '')
    yield finding('Reprodução', None, 'Configuração persistida', 'A seleção não confirma quadros apresentados.',
                  'Confira o movimento e o retorno ao fundo estático no Plasma.')


def video():
    qt = [name for name in ('ffmpeg', 'gstreamer') if (QT / f'lib{name}mediaplugin.so').is_file()]
    yield finding('Backends de mídia Qt 6 instalados', True if qt else None,
                  ', '.join(qt) or 'Nenhum localizado', 'Plugin de mídia ausente ou em outro prefixo.',
                  'Confira a instalação do Qt Multimedia.')
    for title, flag, pattern, choices in (
        ('Decodificadores FFmpeg', '-decoders', r'^\s*V\S{5}\s+(\w+)\s',
         ('h264', 'mpeg4', 'vp8', 'vp9', 'gif', 'webp', 'apng', 'hevc', 'av1', 'libdav1d')),
        ('APIs compiladas no FFmpeg', '-hwaccels', r'^(\w+)$',
         ('vaapi', 'qsv', 'cuda', 'vdpau', 'drm', 'vulkan', 'opencl')),
        ('Formatos de pixel FFmpeg', '-pix_fmts', r'^[IOHBP.]{5}\s+(\w+)\s',
         ('nv12', 'yuv420p', 'vaapi', 'p010le')),
    ):
        output = run('ffmpeg', '-hide_banner', flag)
        names = set(re.findall(pattern, output or '', re.M))
        found = [name for name in choices if name in names]
        yield finding(title, True if found else None, ', '.join(found) or 'Sem leitura',
                      'FFmpeg indisponível ou sem os itens consultados.', 'Confira a versão local do FFmpeg.')
    va = run('vainfo')
    profiles = sorted(set(re.findall(
        r'^\s*VAProfileH264(Baseline|ConstrainedBaseline|Main|High)\s*:\s*VAEntrypointVLD\b', va or '', re.M)))
    yield finding('H.264 VA-API', True if profiles else None,
                  'Perfis anunciados · ' + ', '.join(profiles) if profiles else 'Aceleração não confirmada',
                  'Driver sem esses perfis ou sem acesso à GPU.',
                  'Em Ivy Bridge confira i915 e vainfo com i965. Comece com 720p.')
    yield finding('Uso efetivo de hardware', None, 'Requer observação durante a reprodução',
                  'A presença de codecs não comprova decodificação acelerada ou transferência sem cópia.',
                  'Compare carga de CPU e atividade do motor de vídeo com a mesma mídia.')


def activity():
    # Aggregate by known executable, without inspecting command lines.
    listing = run('ps', '-U', str(os.getuid()), '-o', 'comm=,rss=')
    jobs = {'Baloo': ('baloo_file', 'baloo_file_extr'), 'KIO': ('kioworker', 'kioslave5'),
            'Plasma': ('plasmashell',), 'KWin': ('kwin_wayland', 'kwin_x11')}
    rows = re.findall(r'^\s*(\S+)\s+(\d+)$', listing or '', re.M)
    for label, names in jobs.items():
        rss = [int(size) for name, size in rows if name in names]
        yield finding('RSS · ' + label, True if rows else None,
                      f'{len(rss)} processos · {sum(rss)//1024} MiB' if rows else 'Sem leitura',
                      'Tabela de processos indisponível.', 'Confira o monitor do sistema.')
    caches = len(list(Path('/var/cache/fontconfig').glob('*.cache-*')))
    icons = Path('/usr/share/icons/hicolor/icon-theme.cache').is_file()
    yield finding('Caches globais', True if caches and icons else None,
                  f'Fontconfig {caches} arquivos · hicolor ' + ('presente' if icons else 'não localizado'),
                  'Cache ausente ou inacessível.', 'Verifique os caches antes de comparar inicializações.')
