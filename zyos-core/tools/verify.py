"""Check clean rebuild, unit tests and each QEMU verdict against the same ISO."""
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile
import time

BUILD = Path('build')
ISO = BUILD / 'ZyOS-Core-x86_64.iso'
REPORT = BUILD / 'validation.json'
CASES = ('BIOS-offline', 'BIOS', 'UEFI-offline', 'UEFI')


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def inputs():
    files = [Path('Makefile')]
    for directory in ['kernel', 'boot', 'examples', 'tools', 'assets', 'optional', 'benchmarks']:
        files.extend(p for p in Path(directory).rglob('*')
                     if p.is_file() and '__pycache__' not in p.parts)
    return {str(p): digest(p) for p in sorted(files)}


def require_result(log, image_hash):
    lines = log.splitlines()
    for case in CASES:
        if lines.count(case + ' OK') != 1:
            raise ValueError('Veredito ausente ou duplicado em ' + case)
    if not lines or lines[-1] != 'RESULT PASS ' + image_hash:
        raise ValueError('Resultado ausente ou associado a outra ISO')


def check_release():
    report = json.loads(REPORT.read_text())
    if (report.get('result') != 'PASS' or report['iso_sha256'] != digest(ISO)
            or report['inputs_sha256'] != inputs()):
        raise ValueError('A imagem ou os fontes mudaram. Execute make verify.')
    return report


def verify():
    REPORT.unlink(missing_ok=True)
    hashes = inputs()
    initial = digest(ISO)
    if initial != Path(str(ISO)+'.sha256').read_text().split()[0]:
        raise SystemExit("A ISO diverge do arquivo de verificação.")
    report = {'iso_sha256': initial, 'bytes': ISO.stat().st_size,
              'inputs_sha256': hashes, 'seconds': {}, 'cases': CASES}
    if report['bytes'] > 530432:
        raise SystemExit('ISO excedeu os 518 KiB da versão 0.3. Revise a alteração.')

    def step(name, command, cwd='.'):
        started = time.monotonic()
        print('Iniciando', name, flush=True)
        with (BUILD / (name+'.log')).open('w') as out:
            subprocess.run(command, cwd=cwd, stdout=out, stderr=subprocess.STDOUT, check=True)
        report['seconds'][name] = round(time.monotonic()-started, 3)

    with tempfile.TemporaryDirectory() as tmp:
        for name, sha in hashes.items():
            copy = Path(tmp)/name
            copy.parent.mkdir(exist_ok=True, parents=True)
            copy.write_bytes(Path(name).read_bytes())
            if digest(copy) != sha:
                raise SystemExit('Arquivo alterado durante a cópia: '+name)
        step('rebuild', ['make', '-j2', 'all'], tmp)
        if digest(Path(tmp)/ISO) != initial:
            raise SystemExit('A recompilação limpa não corresponde à ISO local.')
    step('unit', ['sh', 'tools/unit.sh'])
    step('integration', ['python3', '-u', 'tools/test.py'])
    require_result((BUILD/'integration.log').read_text(), initial)
    if initial != digest(ISO) or inputs() != hashes:
        raise SystemExit('A imagem ou algum arquivo mudou durante os testes.')
    report['result'] = 'PASS'
    tmp = REPORT.with_suffix('.tmp')
    tmp.write_text(json.dumps(report, indent=2, sort_keys=True)+'\n')
    tmp.replace(REPORT)
    print('PASS', initial, report['seconds'])


if __name__ == '__main__':
    verify()
