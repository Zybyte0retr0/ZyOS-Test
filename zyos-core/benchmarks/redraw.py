"""Amostras da entrada HMP até o primeiro FRAME concluído, em TCG sem disco."""
from hashlib import sha256
from pathlib import Path
import os
import statistics
import subprocess
import tempfile
import time

share = Path(os.environ.get("SYS", "/usr")) / "share"
iso = Path("build/ZyOS-Core-x86_64.iso")

def measure(log):
    cmd = ["qemu-system-x86_64", "-accel", "tcg", "-m", "8", "-nic", "none",
           "-L", str(share/"seabios"), "-L", str(share/"qemu"), "-vga", "std",
           "-display", "none", "-boot", "d", "-cdrom", str(iso),
           "-debugcon", "file:"+str(log), "-monitor", "stdio"]
    with subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL) as vm:
        def wait_for(tag, start):
            while time.monotonic()-start < 6:
                if log.exists() and tag in log.read_bytes():
                    return (time.monotonic()-start)*1000
                time.sleep(.001)
            raise RuntimeError("VM sem resposta")
        def press(key):
            time.sleep(.045)
            old = log.stat().st_size
            start = time.monotonic()
            vm.stdin.write(f'sendkey {key} 15\n'.encode())
            vm.stdin.flush()
            while time.monotonic()-start < 5:
                if b"FRAME\n" in log.read_bytes()[old:]:
                    return round((time.monotonic()-start)*1000, 1)
                time.sleep(.001)
            raise RuntimeError("Sem quadro para "+key)
        def sample(label,key):
            press(key)
            times=[press(key) for _ in range(11)]
            print(label, "ms", times, "mediana", statistics.median(times),flush=True)
        try:
            wait_for(b'DESKTOP\n', time.monotonic())
            press('f8')
            sample("Digitar no editor",'a')
            press('alt-f4')
            press('f4')
            sample("Explorador automático",'right')
            press('alt-f4')
            press('f9')
            press('g')
            press('alt-f4')
            press('f4')
            sample("Explorador opaco",'right')
            press('alt-f4')
            press('f9')
            press('g')
            press('alt-f4')
            press('f4')
            sample("Explorador com desfoque",'right')
            press('f10')
            vm.stdin.write(b'sendkey ret 15\n')
            vm.stdin.flush()
            if vm.wait(timeout=5) or b'OFF\n' not in log.read_bytes():
                raise RuntimeError('Desligamento incompleto')
        finally:
            if vm.poll() is None:
                vm.kill()

if __name__ == '__main__':
    print(iso,sha256(iso.read_bytes()).hexdigest())
    with tempfile.TemporaryDirectory() as folder:
        measure(Path(folder)/'debug')
