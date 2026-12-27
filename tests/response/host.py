"""Boot two independent, checksum-verified Live systems on the same KVM worker."""
from pathlib import Path
import subprocess
import sys
import statistics
import time

samples = {}
for number in range(5):
    for version in ([5, 6] if number % 2 == 0 else [6, 5]):
        root = Path(sys.argv[1]) / str(version)
        mode = 'Apps' if number == 0 else 'Boot'
        serial = root / 'serial'
        serial.write_text('')
        cmd = ['qemu-system-x86_64', '-machine', 'q35', '-accel', 'kvm', '-cpu', 'host',
               '-m', '4096', '-smp', '2', '-nic', 'none', '-display', 'none', '-monitor', 'none',
               '-vga', 'virtio', '-serial', f'file:{serial}', '-smbios', f'type=1,product=ZyOS-QA,version={mode}',
               '-cdrom', root / 'live.iso', '-kernel', root / 'kernel', '-initrd', root / 'initrd',
               '-append', 'boot=live components username=zyos hostname=zyos locales=pt_BR.UTF-8 '
               'keyboard-layouts=br keyboard-model=abnt2 live-config.nocomponents=sudo,policykit quiet splash']
        start = time.monotonic()
        with subprocess.Popen(cmd) as vm:
            try:
                pending = set()
                while time.monotonic() - start < (400 if mode == 'Apps' else 120):
                    if vm.poll() is not None:
                        raise RuntimeError('QEMU encerrou antes da sessão')
                    for line in serial.read_text(errors='ignore').split('\n')[:-1]:
                        if not line.startswith('RESP ') or line in pending:
                            continue
                        pending.add(line)
                        elapsed = round((time.monotonic()-start)*1000)
                        print(version, number, elapsed, line.strip())
                        key, *rest = line.split()[1:]
                        if key == 'ERROR':
                            raise RuntimeError(line)
                        if key in ('PANEL', 'SESSION'):
                            samples.setdefault((version, key), []).append(elapsed)
                        if key == 'IDLE':
                            for field, value in zip(('RAM_MiB', 'CPU_pct'), rest):
                                samples.setdefault((version, field), []).append(float(value))
                        if key == 'APP':
                            print(f'::notice::A{version}', line.strip())
                        if key == 'DONE':
                            break
                    else:
                        time.sleep(.05)
                        continue
                    break
                else:
                    raise RuntimeError(f'Sem resposta da Alpha {version}')
            finally:
                vm.terminate()
for key, values in samples.items():
    assert len(values) == 5
    print('::notice::', *key, values, 'mediana', statistics.median(values))
