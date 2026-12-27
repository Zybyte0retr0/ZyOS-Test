"""Independently check both installed-VM logs, without replaying the VMs."""
import hashlib
from pathlib import Path
import re
import sys


def verify(text, firmware, cycles):
    def require(ok, label):
        if not ok:
            raise ValueError(f'{firmware} · {label}')

    require(cycles in (1, 20), 'ciclos')
    stages = ['first', 'update', 'alternate', 'original', 'default', 'widgets'] + ['cycle'] * (cycles - 1)
    starts = re.findall(r'^QEMU (kvm|tcg) (bios|uefi) instalado sem ISO$', text, re.M)
    require(len(starts) == 1 and starts[0][1] == firmware, 'QEMU instalado')
    accel = starts[0][0]
    require(f'ZYOS_INSTALL_PASS {firmware}' in text, 'saída final')
    require('LAB ERROR' not in text and 'LAB BLOCKED' not in text, 'erro ou bloqueio')
    chunks = re.split(r'^Boot (?=\d+, )', text, flags=re.M)[1:]
    require(len(chunks) == len(stages), 'quantidade de boots')
    ids = set()
    kernels = []
    rows = []
    for n, (stage, chunk) in enumerate(zip(stages, chunks), 1):
        cycle = max(0, n - 5)
        header = f'{n}, {stage} firmware={firmware} accel={accel} cycle={cycle}'
        require(chunk.splitlines()[0] == header, f'ordem boot {n}')
        events = re.findall(r'^(?:[\d.]+s )?LAB (.+)$', chunk, re.M)
        required = {'services-ok', 'done', f'boot-complete boot={n} cycle={cycle} exit=0'}
        if stage == 'first':
            required.update(('first-boot', 'sudo-wrong-password-rejected', 'su-locked-rejected'))
        elif stage == 'update':
            required.update(('persistence', 'network', 'apt-index', 'apt-upgrade', 'grub-reinstall', 'regenerated'))
        else:
            required.add('persisted ' + stage)
        if n >= 5:
            required.update(('auth-accepted', 'wayland-created', 'session-responsive',
                             'desktop-ready', 'screen-locked', 'screen-unlocked'))
        if stage == 'default':
            required.update(('motion-frames-confirmed', 'motion-unlocked', 'motion-restored'))
        if stage == 'widgets':
            required.add('widget-persisted-removed')
        require(required <= set(events), f'boot {n} faltou {sorted(required.difference(events))}')
        boot_ids = re.findall(r'LAB boot-id ([a-f0-9-]{36})', chunk)
        require(len(boot_ids) == 1 and boot_ids[0] not in ids, f'identificador boot {n}')
        ids.update(boot_ids)
        kernel = re.findall(r'LAB login-sudo kernel=([\w.+-]+)', chunk)
        require(len(kernel) == 1, f'kernel boot {n}')
        kernels.extend(kernel)
        # GitHub clips individual check annotations at 4096 bytes. Retain the
        # measurements without copying serial output or identifiers.
        def metric(prefix):
            hits = re.findall(r'LAB ' + prefix + r'(\d+(?:\.\d+)?)\b', chunk)
            require(len(hits) == 1, f'boot {n} {prefix}')
            return hits[0]

        prompt = metric('getty boot-seconds=')
        login = metric('session-responsive-observed-ms ') if n >= 5 else '-'
        unlock = metric('screen-unlocked-observed-ms ') if n >= 5 else '-'
        video = metric('motion-unlocked-observed-ms ') if stage == 'default' else '-'
        rows.append(f'{n},{cycle},{kernel[0]},{prompt},{login},{unlock},{video}')
    require(kernels[2] != kernels[0] and all(k == kernels[0] for k in kernels[3:]), 'retorno do kernel')
    return f'{firmware} {accel} boots={len(ids)} ciclos={cycles} sessoes={cycles+1}', rows


if __name__ == '__main__':
    for firmware in ('bios', 'uefi'):
        data = (Path(sys.argv[1]) / ('install-' + firmware) / 'lab.log').read_bytes()
        result, rows = verify(data.decode('utf-8', errors='replace'), firmware, int(sys.argv[2]) or 1)
        print(f'::notice::{result} sha256-log={hashlib.sha256(data).hexdigest()}')
        for i in range(0, len(rows), 10):
            print(f'::notice::boots {firmware} ' + ' '.join(rows[i:i + 10]))
