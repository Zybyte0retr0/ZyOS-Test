"""Aggregate the two firmware jobs for the kit, using the exact ISO tested in CI."""
import json
import os
from pathlib import Path
import shutil
import sys
from zipfile import ZipFile

root = Path(__file__).resolve().parents[1]
dist = root / 'dist'
os.chdir(root / 'zyos-core')
sys.path.insert(0, str(Path('tools').resolve()))
import kit
import verify

meta = json.loads((dist / 'build.json').read_text())
image = dist / kit.iso_name
sha = verify.digest(image)
if (meta['revision'] != {'sha': os.environ['GITHUB_SHA'], 'core_modified': False}
        or meta['sha256'] != sha or meta['image'] != image.name):
    raise SystemExit('A ISO não corresponde à revisão testada.')

evidence = Path(os.environ['RUNNER_TEMP']) / 'firmware'
logs = {}
for mode in ('BIOS', 'UEFI'):
    folder = evidence / mode / 'dist'
    result = (folder / 'integration.log').read_text()
    if result.splitlines()[-1] != 'RESULT PASS ' + sha:
        raise SystemExit('ISO divergente no teste de integração ' + mode)
    for case in (mode, mode + '-offline'):
        if result.splitlines().count(case + ' OK') != 1:
            raise SystemExit('Veredito inválido em ' + case)
    if (folder / 'usb.log').read_text().splitlines()[-1] != 'USB PASS ' + sha:
        raise SystemExit('Veredito USB inválido em ' + mode)
    for name in ('session.log', 'integration.log', 'usb.log'):
        logs[mode + '/' + name] = verify.digest(folder / name)

verify.BUILD.mkdir(exist_ok=True)
shutil.copyfile(image, verify.ISO)
Path(str(verify.ISO) + '.sha256').write_text(sha + '  ' + verify.ISO.name + '\n')
for name in ('ola.exe', 'horizonte.png'):
    shutil.copyfile(evidence / 'BIOS' / 'zyos-core/build' / name, verify.BUILD / name)
report = {
    'result': 'PASS', 'iso_sha256': sha, 'bytes': image.stat().st_size,
    'inputs_sha256': verify.inputs(), 'cases': [*verify.CASES, 'BIOS-USB', 'UEFI-USB'],
    'logs_sha256': logs, 'commit': os.environ['GITHUB_SHA'],
    'run': os.environ['GITHUB_RUN_ID'],
}
verify.REPORT.write_text(json.dumps(report, indent=2, sort_keys=True) + '\n')
kit.pack()
archive = verify.BUILD / (kit.release + '-QEMU.zip')
with ZipFile(archive) as zipfile:
    if zipfile.testzip() or zipfile.read(image.name) != image.read_bytes():
        raise SystemExit('Falha na verificação do kit.')
shutil.copyfile(archive, dist / archive.name)
