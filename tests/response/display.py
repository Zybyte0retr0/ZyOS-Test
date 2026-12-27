"""Read disposable guest scanout via QMP. No client-side screenshots."""
import json
import socket
import time


def observe(root, menu):
    with socket.socket(socket.AF_UNIX) as channel:
        channel.settimeout(10)
        channel.connect(str(root / 'qmp'))
        with channel.makefile('rb') as stream:
            def request(command, **args):
                channel.sendall(json.dumps(dict(execute=command, arguments=args)).encode() + b'\n')
                while True:
                    reply = json.loads(stream.readline())
                    if 'error' in reply:
                        raise RuntimeError(reply)
                    if 'return' in reply:
                        return

            def frame():
                path = root / 'screen.ppm'
                request('screendump', filename=str(path))
                fmt, dimensions, depth, pixels = path.read_bytes().split(b'\n', 3)
                width, height = map(int, dimensions.split())
                if (fmt, depth) != (b'P6', b'255') or len(pixels) != width * height * 3:
                    raise ValueError('Framebuffer QEMU inválido')
                # Sample the center where the launcher appears. Ignore the panel and clock.
                grid = [pixels[3*(y*width+x)+1] for y in range(height//5, 4*height//5, 12)
                        for x in range(width//4, 3*width//4, 12)]
                return (width, height), grid

            def changed():
                size, grid = frame()
                if size != resolution:
                    raise RuntimeError('Resolução mudou durante o teste')
                return sum(abs(a-b) > 18 for a, b in zip(grid, baseline)) / len(grid)

            def key(*names):
                request('send-key', keys=[dict(type='qcode', data=name) for name in names],
                        **{'hold-time': 50})

            if 'QMP' not in json.loads(stream.readline()):
                raise RuntimeError('QMP indisponível')
            request('qmp_capabilities')
            resolution, baseline = frame()
            if not menu:
                return resolution, []
            times = []
            for _ in range(11):
                start = time.monotonic()
                key('alt', 'f1')
                while changed() < .12:
                    if time.monotonic() - start > 5:
                        return resolution, times
                    time.sleep(.02)
                elapsed = round((time.monotonic() - start) * 1000)
                time.sleep(.6)
                opened = changed() >= .12
                key('esc')
                time.sleep(.6)
                if not opened or changed() >= .05:
                    break
                times.append(elapsed)
            return resolution, times
