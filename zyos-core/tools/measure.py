"""Mede boot a frio e busca o menor número inteiro de MiB com desktop e desligamento."""
from pathlib import Path
import os,sys,time,statistics,tempfile,subprocess,hashlib
share=Path(os.getenv('SYS','/usr'))/'share'
default=Path('build/ZyOS-Core-x86_64.iso')
profile=sys.argv[1:2]==['--profile']
paired=profile or sys.argv[1:2]==['--compare']
iso=default if paired or len(sys.argv)<2 else Path(sys.argv[1])
print(iso.name,iso.stat().st_size,'bytes',hashlib.sha256(iso.read_bytes()).hexdigest(),flush=True)

def run(efi,ram,iso=iso,limit=10):
    with tempfile.TemporaryDirectory() as d:
        log=Path(d)/'debug'
        cmd=['qemu-system-x86_64','-L',str(share/'seabios'),'-L',str(share/'qemu'),
             '-accel','tcg','-m',str(ram),'-boot','d','-cdrom',str(iso),'-nic','none',
             '-display','none','-monitor','stdio','-no-reboot','-vga','std','-debugcon','file:'+str(log)]
        if efi:
            for name,flag in [('CODE','readonly'),('VARS','snapshot')]:
                cmd+=['-drive',f"if=pflash,format=raw,{flag}=on,file={share/'OVMF'/('OVMF_'+name+'_4M.fd')}"]
        start=time.monotonic()
        vm=subprocess.Popen(cmd,stdin=subprocess.PIPE,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        entry=None
        try:
            while vm.poll() is None and time.monotonic()-start<limit:
                messages=log.read_bytes() if log.exists() else b''
                now=time.monotonic()
                if not entry and (b'UEFI\n' if efi else b'BIOS\n') in messages:
                    entry=now
                if entry is not None and b'DESKTOP\n' in messages:
                    elapsed=now-(entry if profile else start)
                    for key in ('f10','ret'):
                        vm.stdin.write(f'sendkey {key} 40\n'.encode())
                        vm.stdin.flush()
                        time.sleep(.15)
                    if vm.wait(timeout=3)==0 and b'OFF\n' in log.read_bytes():
                        return round(elapsed,3)
                    break
                time.sleep(.002 if profile else .01)
        except (subprocess.TimeoutExpired,BrokenPipeError):
            pass
        finally:
            if vm.poll() is None:
                vm.kill()
                vm.wait()
        return None

for efi,standard in [(False,8),(True,64)]:
    mode='UEFI' if efi else 'BIOS'
    if paired:
        if profile: print("Entrada do kernel até DESKTOP, segundos")
        images=[Path(sys.argv[2]),iso]
        samples=[[],[]]
        for i in range(7):
            for j in (i%2,1-i%2):
                seconds=run(efi,standard,images[j])
                if seconds is None: raise RuntimeError(f"Falha no boot de {images[j]}")
                samples[j].append(seconds)
        for name,values in zip(images,samples):
            print(mode,standard,'MiB',name.name,values,'mediana',statistics.median(values),flush=True)
        continue
    times=[run(efi,standard) for i in range(3)]
    if None in times: raise SystemExit(f"Falha no boot de referência em {mode}")
    print(mode,standard,'MiB',times,'mediana',statistics.median(times),flush=True)
    hi,lo=standard,0
    while hi-lo>1:
        mid=(lo+hi)//2
        ok=run(efi,mid)
        print(mode,mid,'MiB',ok or 'falhou',flush=True)
        if ok: hi=mid
        else: lo=mid
    print(mode,'mínimo observado',hi,'MiB',flush=True)
