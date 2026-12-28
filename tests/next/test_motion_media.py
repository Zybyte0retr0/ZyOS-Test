"""Isolated conversions on disposable local clips. No desktop or GPU required."""
import json
import os
from pathlib import Path
import shutil
import subprocess as sp
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'linux/overlay/usr/local/lib/zyos'))
import motion_media as media


class Policy(unittest.TestCase):
    info = dict(duration=400, fps=60, width=3840, height=2160)

    def test_profile_and_screen_caps(self):
        self.assertEqual(media._plan(self.info, dict(profile='economy', fps=60, resolution=2160))[2:4],
                         (720, 15))
        self.assertEqual(media._plan(self.info, dict(profile='balanced', screen_height=768))[2:4],
                         (768, 30))
        self.assertEqual(media._plan(self.info, dict(profile='quality', resolution='original'))[2:4],
                         (2160, 60))
        with patch.object(media, '_automatic', return_value='economy'):
            self.assertEqual(media._plan(self.info, {})[2:4], (720, 15))
        self.assertLess(media.estimate(self.info, dict(profile='balanced', end=5)),
                        media.estimate(self.info, dict(profile='balanced', end=300)))

    def test_invalid_range(self):
        for options in [dict(start=-1), dict(start=2, end=2), dict(end=410), dict(end=float('nan')),
                        dict(fps=78), dict(resolution=800), dict(profile='invalid')]:
            with self.subTest(options=options), self.assertRaises(ValueError):
                media.estimate(self.info, options)

    def test_unsafe_input(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root/'empty.mp4').touch()
            os.mkfifo(root/'fifo.webm')
            (root/'link.mov').symlink_to('/dev/zero')
            for name in ('empty.mp4', 'fifo.webm', 'link.mov', 'removed.mp4', 'playlist.m3u8',
                         'animated.webp', 'https://example.invalid/remote.mp4'):
                with self.subTest(source=name), self.assertRaises((ValueError, OSError)):
                    media.probe(root / name)
            with patch('os.geteuid', return_value=0), self.assertRaisesRegex(ValueError, 'usuário'):
                media.probe(root/'empty.mp4')


@unittest.skipUnless(os.geteuid() and all(shutil.which(x) for x in ('bwrap', 'ffmpeg', 'ffprobe')),
                     'Requer FFmpeg, FFprobe e Bubblewrap com usuário não privilegiado')
class Import(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if 'fd' not in sp.check_output(['ffmpeg', '-hide_banner', '-protocols'], text=True).split():
            raise unittest.SkipTest('Este FFmpeg não lê por descritor.')
        if sp.run(['bwrap', '--unshare-all', '--ro-bind', '/usr', '/usr', '--symlink', 'usr/lib', '/lib',
                   '--symlink', 'usr/lib64', '/lib64', '--', '/usr/bin/true'], capture_output=True).returncode:
            raise unittest.SkipTest('Namespaces indisponíveis neste executor.')

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.dest = self.root / 'library'
        self.dest.mkdir(mode=0o700)

    def sample(self, ext, size='192x120', seconds=1, fps=24, audio=False):
        source = self.root / f'orígem {size}.{ext}'
        args = ['ffmpeg', '-loglevel', 'error', '-f', 'lavfi', '-i',
                f'testsrc2=s={size}:r={fps}:d={seconds}']
        if audio:
            args.extend(['-f', 'lavfi', '-i', f'sine=frequency=420:duration={seconds}'])
        sp.run([*args, '-threads', '2', source], check=True)
        return source

    def test_six_formats(self):
        for extension in ('mp4', 'mkv', 'webm', 'mov', 'gif', 'apng'):
            with self.subTest(extension=extension):
                path = self.sample(extension)
                self.assertAlmostEqual(media.probe(path)['duration'], 1, delta=0.06)
                self.assertTrue(media.preview(path, 0.1).startswith(b'\xff\xd8'))
                token = media.prepare(path, self.dest, dict(profile='balanced', start=.15, end=.75))
                self.assertRegex(token, r'^[a-f0-9]{32}-v7$')
                output = self.dest / token
                meta = json.loads((output/'meta.json').read_text())
                self.assertEqual((meta['width'], meta['height']), (192, 120))
                self.assertAlmostEqual(meta['duration'], .6, delta=.06)
                self.assertTrue((output/'poster.jpg').read_bytes().startswith(b'\xff\xd8'))
                self.assertNotIn(str(self.root), str(meta))

    def test_trim_audio_and_progress(self):
        source = self.sample('mp4', '180x320', seconds=12, audio=True)
        original = source.read_bytes()
        samples = []
        token = media.prepare(source, self.dest, dict(profile='balanced', start=5.4, end=11.8,
                                                       poster=8.5, fps=30), samples.append)
        self.assertEqual(source.read_bytes(), original)
        self.assertEqual(samples, sorted(samples))
        self.assertEqual((samples[0], samples[-1]), (0, 100))
        video = self.dest/token/'video.mp4'
        info = media.probe(video)
        self.assertAlmostEqual(info['duration'], 6.4, delta=.05)
        self.assertEqual((info['fps'], info['width'], info['height']), (24, 180, 320))
        streams = json.loads(sp.check_output(['ffprobe', '-v', 'error', '-show_entries',
                                               'stream=codec_name,pix_fmt', '-of', 'json', video]))
        self.assertEqual(streams['streams'], [{'codec_name': 'h264', 'pix_fmt': 'yuv420p'}])

    def test_wide_and_large_source(self):
        source = self.sample('mp4', '640x160')
        # Append a sparse free box, without allocating a half-gigabyte test video.
        length = 513 * media.MIB
        with source.open('ab') as out:
            out.write(length.to_bytes(4, 'big') + b'free')
            out.truncate(out.tell() + length - 8)
        token = media.prepare(source, self.dest, dict(profile='economy'))
        self.assertLess((self.dest/token/'video.mp4').stat().st_size, media.MIB)
        self.assertEqual(media.probe(self.dest/token/'video.mp4')['fps'], 15)

    def test_failed_and_cancelled_transactions(self):
        bad = self.root / 'bad.mov'
        bad.write_text('#EXTM3U\nhttps://example.invalid/remote')
        with self.assertRaises(ValueError):
            media.prepare(bad, self.dest, {})
        source = self.sample('mp4')
        with self.assertRaisesRegex(ValueError, 'insuficiente'):
            media.prepare(source, self.dest, dict(max_mib=1))
        progress = []
        with self.assertRaises(InterruptedError):
            media.prepare(source, self.dest, {}, progress.append, lambda: len(progress) >= 2)
        self.assertEqual(list(self.dest.iterdir()), [])

    def test_resolution_and_frame_rate(self):
        for size, fps in ((720, 15), (1080, 24), (1440, 30), (2160, 60)):
            with self.subTest(height=size, fps=fps):
                dimensions = f'{size*16//9}x{size}'
                source = self.sample('mp4', dimensions, seconds=.2, fps=fps)
                token = media.prepare(source, self.dest, dict(profile='quality', resolution=size, fps=fps))
                info = media.probe(self.dest/token/'video.mp4')
                self.assertEqual((info['height'], info['fps']), (size, fps))


if __name__ == '__main__':
    unittest.main()
