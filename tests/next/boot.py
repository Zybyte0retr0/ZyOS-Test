"""Run the unmodified ISO, wait for assertions from Konsole and capture the framebuffer."""
from contextlib import contextmanager
from pathlib import Path
from splash import verify
import os, subprocess as sp, sys, time, socket, json, tempfile
mode, medium = sys.argv[1:]
assert mode in ('bios','uefi') and medium in ('cd','usb')
out = Path('out/next')
iso = out / ('ZyOS-' + Path('VERSION').read_text().strip() + '-x86_64.iso')
name = mode + '-' + medium
share = Path(os.getenv('SYS','/usr'))/'share'
serial = out / (name+'.txt')
serial.write_text('')
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from accelerator import select_accelerator
accel = select_accelerator(require_kvm=os.getenv('ZYOS_REQUIRE_KVM') == '1')
cmd = ['qemu-system-x86_64','-L',str(share/'seabios'),'-L',str(share/'qemu'),
       '-machine','q35','-accel',accel,'-cpu','host' if accel=='kvm' else 'max',
       '-smp','2','-m','4096','-device','qemu-xhci,id=x','-device','usb-tablet,bus=x.0',
       '-smbios','type=1,product=ZyOS-QA','-nic','user,model=virtio-net-pci','-vga','virtio',
       '-serial','file:'+str(serial),'-display','none','-no-reboot','-monitor','stdio']
if name == 'bios-usb' and accel == 'kvm':
    cmd[cmd.index('-cpu') + 1] = 'IvyBridge'
review = name == 'uefi-usb'
if review:
    cmd[cmd.index('type=1,product=ZyOS-QA')] += ',version=Review'
runtime = tempfile.TemporaryDirectory()
qmp = runtime.name + '/monitor'
cmd += ['-qmp', 'unix:'+qmp+',server=on,wait=off']

@contextmanager
def monitor():
    with socket.socket(socket.AF_UNIX) as channel:
        channel.settimeout(10)
        channel.connect(qmp)
        stream = channel.makefile('rb')
        def request(operation, arguments):
            channel.sendall(json.dumps(dict(execute=operation, arguments=arguments)).encode()+b'\n')
            while True:
                reply=json.loads(stream.readline())
                if 'error' in reply: raise RuntimeError(reply)
                if 'return' in reply: break
        assert 'QMP' in json.loads(stream.readline())
        request('qmp_capabilities', {})
        try:
            yield request
        finally:
            stream.close()

def click():
    with monitor() as request:
        request('input-send-event', {'events':[
            dict(type='abs',data=dict(axis=axis,value=16384)) for axis in 'xy']})
        for down in (True,False):
            time.sleep(.25)
            request('input-send-event',{'events':[dict(type='btn',data=dict(button='left',down=down))]})
        vm.stdin.write('sendkey a 100\n')
        vm.stdin.flush()

if medium=='cd':
    cmd += ['-boot','d','-cdrom',str(iso)]
else:
    cmd += ['-drive',f'if=none,id=stick,format=raw,file={iso},readonly=on',
            '-device','usb-storage,bus=x.0,drive=stick,removable=on,bootindex=1']
if mode=='uefi':
    for typ,flag in [('CODE','readonly'),('VARS','snapshot')]:
        cmd += ['-drive',f'if=pflash,format=raw,{flag}=on,file={share}/OVMF/OVMF_{typ}_4M.fd']
start = time.monotonic()
print(name,accel,flush=True)
with sp.Popen(cmd,stdin=sp.PIPE,stdout=sp.DEVNULL,text=True) as vm:
    def capture(label):
        # QMP acknowledges only once the complete PNG is available.
        frame = Path(runtime.name) / "frame.png"
        with monitor() as request:
            request("screendump", {"filename": str(frame), "format": "png"})
        if label == "early" and not verify(frame):
            return False
        # The output directory may reside on a different filesystem.
        (out / f"{name}-{label}.png").write_bytes(frame.read_bytes())
        return True

    (out / f"{name}-early.png").unlink(missing_ok=True)
    try:
        seen=set()
        views = set()
        while vm.poll() is None and time.monotonic()-start < (320 if accel=='kvm' else 1800):
            elapsed=int(time.monotonic()-start)
            data=serial.read_text(errors='replace')
            if 'ZYOS_ERROR' in data: raise RuntimeError(data[-800:])
            if review:
                for label in ('files', 'desktop', 'launcher', 'terminal', 'chromium'):
                    if f'ZYOS_VIEW_{label}' in data and label not in views:
                        if label == 'launcher':
                            vm.stdin.write('sendkey alt-f1 100\n')
                            vm.stdin.flush()
                            time.sleep(.7)
                        capture(label)
                        if label == 'launcher':
                            vm.stdin.write('sendkey esc 100\n')
                            vm.stdin.flush()
                        views.add(label)
            if 'ZYOS_INPUT_READY' in data and 'ZYOS_INPUT_OK' not in data:
                click()
            for mark in ['ZYOS_LIVE','ZYOS_INPUT_OK','ZYOS_SESSION','ZYOS_TERMINAL','ZYOS_DEV_OK','ZYOS_BROWSER_OK','ZYOS_THEME_OK','ZYOS_DOCTOR_OK','ZYOS_PASS']:
                if mark in data and mark not in seen:
                    print(mark,elapsed,'s',flush=True)
                    seen.add(mark)
                    if mark in ('ZYOS_SESSION','ZYOS_TERMINAL','ZYOS_PASS'):
                        capture(mark)
            if 'ZYOS_SESSION' in seen and 'early' not in seen:
                raise RuntimeError(f"{name}: sessão iniciada sem captura válida do Plymouth")
            if 'ZYOS_PASS' in seen:
                assert len(seen - {'early'}) == 9
                if review:
                    assert len(views) == 5 and 'ZYOS_PERF ' in data
                break
            if elapsed >= 4 and 'early' not in seen and capture('early'):
                print('ZYOS_SPLASH_OK', elapsed, 's', flush=True)
                seen.add('early')
            time.sleep(.25 if review and 'ZYOS_THEME_OK' in seen else (1 if 'early' in seen or accel == 'tcg' else .4))
        else:
            raise RuntimeError('Sem confirmação no prazo: '+serial.read_text(errors='replace')[-800:])
    finally:
        if vm.poll() is None:
            try: capture('final')
            finally: vm.terminate()
