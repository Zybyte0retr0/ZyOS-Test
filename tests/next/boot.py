"""Run the unmodified ISO, wait for assertions from Konsole and capture the framebuffer."""
from pathlib import Path
import os, subprocess as sp, sys, time
mode, medium = sys.argv[1:]
assert mode in ('bios','uefi') and medium in ('cd','usb')
out = Path('out/next')
iso = out / ('ZyOS-' + Path('VERSION').read_text().strip() + '-x86_64.iso')
name = mode + '-' + medium
share = Path(os.getenv('SYS','/usr'))/'share'
serial = out / (name+'.txt')
serial.write_text('')
accel = 'kvm' if os.access('/dev/kvm',os.W_OK) else 'tcg'
cmd = ['qemu-system-x86_64','-L',str(share/'seabios'),'-L',str(share/'qemu'),
       '-machine','q35','-accel',accel,'-cpu','host' if accel=='kvm' else 'max',
       '-smp','2','-m','4096','-device','qemu-xhci,id=x','-device','usb-tablet,bus=x.0',
       '-smbios','type=1,product=ZyOS-QA','-nic','user,model=virtio-net-pci','-vga','virtio',
       '-serial','file:'+str(serial),'-display','none','-no-reboot','-monitor','stdio']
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
        path = out/(name+'-'+label+'.png')
        vm.stdin.write(f'screendump {path} -f png\n')
        vm.stdin.flush()
        time.sleep(1)
        if not path.exists(): raise RuntimeError('Captura indisponível')
    try:
        seen=set()
        while vm.poll() is None and time.monotonic()-start<600:
            elapsed=int(time.monotonic()-start)
            data=serial.read_text(errors='replace')
            for mark in ['ZYOS_SESSION','ZYOS_TERMINAL','ZYOS_DEV_OK','ZYOS_BROWSER_OK','ZYOS_PASS']:
                if mark in data and mark not in seen:
                    print(mark,elapsed,'s',flush=True)
                    seen.add(mark)
                    if mark in ('ZYOS_SESSION','ZYOS_TERMINAL','ZYOS_PASS'):
                        capture(mark)
            if 'ZYOS_PASS' in seen:
                assert len(seen - {'early'})==5
                break
            if 'ZYOS_ERROR' in data: raise RuntimeError(data[-800:])
            if elapsed>=25 and 'early' not in seen:
                capture('early')
                seen.add('early')
            time.sleep(1)
        else:
            raise RuntimeError('Sem confirmação no prazo: '+serial.read_text(errors='replace')[-800:])
    finally:
        if vm.poll() is None:
            try: capture('final')
            finally: vm.terminate()
