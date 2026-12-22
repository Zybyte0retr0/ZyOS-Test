"""Prova óptica do ZyOS. Eventos PS/2, dois processos com o mesmo ZyFS e um sem disco."""
import argparse,contextlib,hashlib,json,os,shutil,socket,subprocess,sys,tempfile,time
from pathlib import Path
from PIL import Image,ImageChops

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'zyos-core/tools'))
from export import read_volume
if not __debug__: raise RuntimeError('Execute sem -O.')
cli=argparse.ArgumentParser()
cli.add_argument('--firmware',choices=['BIOS','UEFI'],required=True)
cli.add_argument('--iso',type=Path,required=True)
args=cli.parse_args()
iso=args.iso.resolve()
output=ROOT/'dist/testes'/args.firmware
output.mkdir(parents=True,exist_ok=True)
share=Path(os.environ.get('SYS','/usr'))/'share'
fingerprint=hashlib.sha256(iso.read_bytes()).hexdigest()
print(args.firmware,iso.name,fingerprint,flush=True)
print(subprocess.check_output(['qemu-system-x86_64','--version'],text=True).splitlines()[0])
print('pc i440FX, VGA std 1024 × 768, teclado e mouse PS/2, 64 MiB, TCG, sem rede')
print('Tempo limite por evento de boot 45 s, QMP 5 s, desligamento 8 s.')

def check_until(test,reason,limit=45):
    start=time.monotonic()
    while not test():
        if time.monotonic()-start>limit:
            raise TimeoutError(reason)
        time.sleep(.04)


class Machine:
    def __init__(self,folder,name,with_disk):
        self.name=name
        self.serial=output/(name+'.serial.txt')
        self.debug=output/(name+'.debug.txt')
        self.sockpath=folder/(name+'.sock')
        self.with_disk=with_disk
        for log in (self.serial,self.debug): log.write_bytes(b'')
        cmd=['qemu-system-x86_64','-L',str(share/'seabios'),'-L',str(share/'qemu'),
             '-machine','pc','-m','64','-accel','tcg','-vga','std','-display','none',
             '-nic','none','-boot','order=d','-no-reboot','-cdrom',str(iso),
             '-serial','file:'+str(self.serial),'-debugcon','file:'+str(self.debug),
             '-qmp','unix:'+str(self.sockpath)+',server=on,wait=off']
        if with_disk: cmd.extend(['-drive',f'file={folder}/dados.img,format=raw,if=ide,index=0'])
        if args.firmware=='UEFI':
            src=share/'OVMF/OVMF_VARS_4M.fd'
            var=folder/(name+'.vars')
            shutil.copyfile(src,var)
            cmd.extend(['-drive',f'if=pflash,readonly=on,format=raw,file={share}/OVMF/OVMF_CODE_4M.fd',
                        '-drive',f'if=pflash,format=raw,file={var}'])
        (output/(name+'.args.json')).write_text(json.dumps(
            [s.replace(str(ROOT),'$ROOT').replace(str(share),'$SYS/share').replace(str(folder),'$TEMP') for s in cmd],indent=2)+'\n')
        self.cmd=cmd

    def begin(self):
        self.vm=subprocess.Popen(self.cmd)
        check_until(self.sockpath.exists,'QMP não abriu',5)
        self.sock=socket.socket(socket.AF_UNIX)
        self.sock.settimeout(5)
        self.sock.connect(str(self.sockpath))
        self.stream=self.sock.makefile('rb')
        assert 'QMP' in json.loads(self.stream.readline())
        self.qmp('qmp_capabilities')
        self.event('DESKTOP_READY')
        required=['KERNEL_ENTERED','VIDEO_READY','INPUT_READY','BOOT PLATFORM',
                  'STORAGE_READY' if self.with_disk else 'STORAGE_VOLATILE',
                  'BOOT STORAGE','BOOT READY','DESKTOP_READY']
        for log in (self.serial,self.debug):
            lines=log.read_text(errors='replace').splitlines()
            assert [line for line in lines if line in required]==required,(self.name,log,lines[-25:])
        print(self.name,'boot e ordem dos marcos confirmados via COM1 e debugcon',flush=True)

    def qmp(self,op,**params):
        self.sock.sendall(json.dumps({'execute':op,'arguments':params}).encode()+b'\n')
        while True:
            raw=self.stream.readline()
            if not raw: raise RuntimeError('QEMU encerrado durante '+op)
            reply=json.loads(raw)
            if 'event' in reply: continue
            if 'error' in reply: raise RuntimeError(reply)
            return reply['return']

    def event(self,name,n=1):
        def reached():
            log=self.debug.read_text(errors='replace')
            if 'PANIC' in log: raise RuntimeError('Exceção registrada pelo kernel')
            if log.count('KERNEL_ENTERED')>1: raise RuntimeError('Reinício inesperado')
            if log.splitlines().count(name)>=n: return True
            if self.vm.poll() is not None: raise RuntimeError('QEMU encerrou sem '+name)
            return False
        check_until(reached,'Sem evento '+name)

    def hmp(self,command):
        assert not self.qmp('human-monitor-command',**{'command-line':command}),command

    def keys(self,*keys):
        for key in keys:
            self.hmp('sendkey '+key+' 28')
            time.sleep(.105)

    def type(self,s):
        keymap={'á':'alt-a','ç':'alt-c','ã':'alt-n','é':'alt-e',' ':'spc',
                '\n':'ret','.':'dot','>':'shift-dot','/':'slash','-':'minus'}
        self.keys(*(keymap.get(c,c) for c in s))

    def move(self,x,y):
        while x or y:
            dx,dy=[max(-95,min(95,k)) for k in (x,y)]
            self.hmp(f'mouse_move {dx} {dy}')
            x-=dx; y-=dy
            time.sleep(.085)

    def button(self,down):
        self.hmp('mouse_button '+str(int(down)))
        time.sleep(.16)

    def photo(self,name):
        time.sleep(.33)
        p=output/(self.name+'-'+name+'.png')
        self.qmp('screendump',filename=str(p),format='png')
        im=Image.open(p).convert('RGB')
        assert im.size==(1024,768) and len(im.getcolors(1024*768))>30
        return im

    def end(self):
        self.keys('f10','ret')
        assert self.vm.wait(timeout=8)==0
        self.event('OFF')

    def cleanup(self):
        if hasattr(self,'vm') and self.vm.poll() is None:
            self.vm.kill(); self.vm.wait()
        for obj in ('stream','sock'):
            if hasattr(self,obj): getattr(self,obj).close()


@contextlib.contextmanager
def guest(tmp,label,disk=True):
    m=Machine(tmp,label,disk)
    try:
        m.begin()
        yield m
        m.end()
    finally:
        m.cleanup()


def check(tmp):
    disk=tmp/'dados.img'
    subprocess.run([sys.executable,ROOT/'zyos-core/tools/disk.py',disk],check=True)
    note='prova ação\nlinha dois'
    with guest(tmp,'primeira') as m:
        m.photo('desktop')
        m.keys('f1'); m.event('HOME')
        m.photo('iniciar')
        # O ponteiro inicial está em (850,620). Notas ocupa a célula central.
        m.move(-338,-190); m.button(True); m.button(False); m.event('EDIT')
        initial=m.photo('notas')
        m.type(note)
        typed=m.photo('digitada')
        assert ImageChops.difference(initial,typed).crop((202,250,541,301)).getbbox()
        # Salvar é o botão à direita na barra do editor. Mova a janela pela barra de título.
        m.move(312,-219); m.button(True); m.button(False)
        m.event('ZYFS SAVED')
        m.move(-314,-62); m.button(True); m.move(-80,-48); m.button(False)
        m.event('WINDOW MOVED')
        dragged=m.photo('arraste')
        assert ImageChops.difference(typed,dragged).crop((98,85,440,173)).getbbox()
        m.keys('f2'); m.type('mkdir ação um\ncd ação um\neditar café.txt\n')
        m.event('EDIT',2)
        m.type('um\ndois'); m.keys('ctrl-s','f2'); m.type('code café.txt\n')
        m.event('CODE')
        m.type(' final'); m.keys('ctrl-s','f2')
        m.type('mv café.txt>versão.txt\ncat versão.txt\n'); m.event('ZYFS RENAME'); m.event('READ')
        m.photo('terminal')
        m.keys('f4','n'); m.type('rascunho'); m.keys('ctrl-s','f4','down','delete','n')
        m.photo('cancelamento')
        assert 'ZYFS DELETE' not in m.debug.read_text()
        m.keys('delete','s','ctrl-s'); m.event('ZYFS DELETE')
    _,_,records=read_volume(disk)
    assert records['notas.txt']['data']==note.encode()
    rec=records['versão.txt']
    assert rec['parent']==records['ação um']['id'] and rec['revision']>2
    assert rec['data']==b'um\ndois final' and 'nota1.txt' not in records
    subprocess.run([sys.executable,ROOT/'zyos-core/tools/export.py',disk,'versão.txt',tmp/'teste.txt'],check=True)
    assert (tmp/'teste.txt').read_bytes()==rec['data']
    with guest(tmp,'segunda') as m:
        m.event('ZYFS RESTORED')
        m.keys('f3'); m.event('EDIT')
        reopened=m.photo('recuperada')
        assert typed.crop((202,250,541,301)).tobytes()==reopened.crop((202,250,541,301)).tobytes()
        m.keys('f2'); m.type('cd ação um\npwd\nls\ncat versão.txt\n'); m.event('READ')
        m.keys('f4'); m.event('FILES'); m.photo('arquivos')
        m.keys('ret'); m.event('EDIT',2); m.photo('versao')
    assert read_volume(disk)[2]['versão.txt']==rec
    with guest(tmp,'temporaria',False) as m:
        m.event('RAM ONLY'); m.keys('f3'); m.type('apenas ram')
        m.keys('ctrl-s'); m.event('SAVE VOLATILE')
        m.photo('temporaria')
        assert 'ZYFS SAVED' not in m.debug.read_text()
    print('APROVADO · PS/2, arraste, troca de processo, leitura UTF-8, exportação, RAM')

with tempfile.TemporaryDirectory() as folder:
    check(Path(folder))
assert hashlib.sha256(iso.read_bytes()).hexdigest()==fingerprint
print('RESULT PASS',args.firmware,fingerprint)
