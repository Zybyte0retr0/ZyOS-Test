"""Testes de ponta a ponta. Disco descartável e HTTP local em QEMU/TCG."""
import json
import hashlib
import os
from pathlib import Path
import socket
import subprocess
import tempfile
import time
import http.server, threading, sys, struct, zlib
from PIL import Image

if not __debug__:
    raise SystemExit("Testes exigem as verificações do Python habilitadas.")

share = Path(os.environ.get("SYS", "/usr")) / "share"
iso = Path("build/ZyOS-Core-x86_64.iso")


def wait_for(test, message, timeout=8):
    end = time.monotonic() + timeout
    while not test():
        if time.monotonic() > end:
            raise RuntimeError(message)
        time.sleep(0.05)


def test(uefi, tmp, port, offline=False):
    mode = "UEFI" if uefi else "BIOS"
    label = mode + ("-offline" if offline else "")
    log = tmp / "debug"
    monitor = tmp / "qmp"
    ram = "64" if uefi else "8"
    disk = tmp/'zy.img'
    subprocess.run([sys.executable,'tools/disk.py',disk,'--exe','build/ola.exe'],check=True)
    if not offline:
        # Importe para uma cópia e confira a preservação do volume de origem.
        old=disk
        original=old.read_bytes()
        disk=tmp/'foto.img'
        subprocess.run([sys.executable,'tools/disk.py',disk,'--base',old,
                        '--wallpaper','build/horizonte.png'],check=True)
        assert original==old.read_bytes()
        assert disk.read_bytes()[:257*512]==original[:257*512]
        imported=disk.read_bytes()[257*512:]
    cmd = ["qemu-system-x86_64", "-accel", "tcg", "-m", ram, "-drive", f"file={disk},if=ide,index=0,format=raw",
           *(["-nic","none"] if offline else ["-netdev","user,id=n","-device",
             "virtio-net-pci,id=placa,netdev=n,disable-modern=on,romfile="]),
           "-L", str(share/"seabios"), "-L", str(share/"qemu"), "-vga", "std",
           "-display", "none", "-boot", "d", "-cdrom", str(iso),
           "-debugcon", "file:"+str(log), "-qmp", f"unix:{monitor},server=on,wait=off"]
    if uefi:
        for file, flags in [("CODE", "readonly=on"), ("VARS", "snapshot=on")]:
            path = share / "OVMF" / f"OVMF_{file}_4M.fd"
            cmd += ["-drive", f"if=pflash,format=raw,{flags},file={path}"]
    vm = subprocess.Popen(cmd)
    try:
        wait_for(monitor.exists, "QMP indisponível")
        sock = socket.socket(socket.AF_UNIX)
        sock.settimeout(5)
        sock.connect(str(monitor))
        stream = sock.makefile("rb")
        assert "QMP" in json.loads(stream.readline())

        def qmp(action, **args):
            sock.sendall(json.dumps(dict(execute=action, arguments=args)).encode()+b"\n")
            while True:
                reply = json.loads(stream.readline())
                if "event" not in reply:
                    assert "return" in reply, reply
                    return reply["return"]

        def hmp(command):
            msg = qmp("human-monitor-command", **{"command-line":command})
            assert not msg, msg

        def keys(*sequence):
            for key in sequence:
                hmp(f"sendkey {key} 25")
                time.sleep(0.085)

        def stage(name, wanted=1, timeout=45):
            wait_for(lambda: log.exists() and log.read_text().splitlines().count(name) >= wanted,
                     f"{mode}: {name} ausente", timeout)
            print(label, name, flush=True)

        def capture(name):
            time.sleep(0.30)
            wait_for(lambda: log.read_text().splitlines()[-1] in ("FRAME","DESKTOP","DESKTOP_READY","RESIZE","WINDOW MOVED"), "Quadro incompleto", 3)
            path = Path(f"build/{label}-{name}.png").absolute()
            qmp("screendump", filename=str(path), format="png")
            img = Image.open(path).convert("RGB")
            assert img.size == (1024, 768)
            assert img.getpixel((255,739)) != img.getpixel((237,722)), "Iniciar ausente"
            assert len(img.getcolors(1024*768))>30, "Captura sem conteúdo"
            return img

        qmp("qmp_capabilities")
        stage('DESKTOP')
        stage(mode)
        stage('ZYFS RESTORED')
        events=log.read_text().splitlines()
        marks=['BOOT PLATFORM','BOOT STORAGE','BOOT READY','DESKTOP']
        assert [event for event in events if event in marks]==marks
        def type_text(s):
            table={'.':'dot',' ':'spc','\n':'ret','/':'slash',':':'shift-semicolon',
                   '=':'equal','+':'shift-equal','-':'minus','<':'shift-comma'}
            keys(*(table.get(ch,ch) for ch in s))
        def command(s):
            keys("f2")
            type_text(s+'\n')
        def menu(s):
            keys("f1")
            type_text(s+'\n')

        def check_storage():
            messages=log.read_text().splitlines()
            assert "ATA TIMEOUT" not in messages and "ZYFS ERROR" not in messages, messages

        if offline:
            stage('NET ABSENT')
            assert 'VIRTIO READY' not in log.read_text()
            assert not any(device["class_info"]["class"]>>8==2
                           for bus in qmp('query-pci') for device in bus['devices'])
            # Acionar o átomo pelo mouse PS/2 e usar a pesquisa real.
            for _ in range(6):
                hmp('mouse_move -99 20')
                time.sleep(.07)
            hmp('mouse_button 1')
            time.sleep(.10)
            hmp('mouse_button 0')
            stage('HOME')
            hmp('mouse_move 85 -32')
            type_text('sistema\n')
            stage('INFO')
            assert capture('system').getpixel((776,747))==(255,85,93)
            command(f'web http://10.0.2.2:{port}/')
            stage("HTTP OFFLINE",timeout=2)
            error_page=capture('recusado')
            type_text('index.html\n')
            stage('HTML LOCAL',2)
            assert capture('local').crop((175,270,800,425)).tobytes()!=error_page.crop((175,270,800,425)).tobytes()
            type_text('zyos://jogo\n')
            stage('PUZZLE')
            capture('jogo')
            keys('5')
            stage('PUZZLE SOLVED')
            keys('ret','1','9')
            stage('PUZZLE SOLVED',2)
            capture('resolvido')
            keys('f8','f11')
            stage("ZY DONE")
            keys('f10','ret')
            assert vm.wait(timeout=5)==0
            stage("OFF")
            check_storage()
            assert "HTTP OK" not in log.read_text()
            Path(f"build/{label}.log").write_bytes(log.read_bytes())
            print(label,'OK')
            return
        stage('VIRTIO READY')
        stage('NET LINK')
        keys('ctrl-s')
        stage('ZYFS SAVED')
        stage('PHOTO READY')
        def desktop_pixels(img):
            # A barra tem a cor de destaque do perfil e o relógio continua ativo.
            return img.crop((0,0,1024,712)).tobytes()
        tactical=capture('desktop')
        assert tactical.getpixel((775,732))==(101,255,154)
        keys('f9','right','right','alt-f4')
        ocean=capture('sistema-oceano')
        assert ocean.getpixel((255,739))==(108,213,255)
        assert desktop_pixels(tactical)!=desktop_pixels(ocean)
        keys('f9','left','left','p')
        stage('WALLPAPER')
        capture('fundos')
        keys('m')
        stage('WALLPAPER PHOTO')
        capture('imagem-selecionada')
        keys('alt-f4')
        photo=capture('imagem-tactical')
        unchanged=desktop_pixels(photo)
        assert unchanged!=desktop_pixels(tactical)
        assert photo.getpixel((255,739))==(255,206,50)
        # Amostra RGB direta do setor de imagem após a ampliação 2x.
        for x,y in [(600,240),(800,640),(320,504)]:
            off=512+3*(512*(y//2)+x//2)
            assert bytes(photo.getpixel((x,y)))==imported[off:off+3]
        keys('f9','right','right','alt-f4')
        other=capture('imagem-oceano')
        assert other.getpixel((255,739))==(108,213,255)
        assert unchanged==desktop_pixels(other)
        keys('f9','ret',*'dd2244','alt-f4')
        adjusted=capture('imagem-editada')
        assert adjusted.getpixel((255,739))==(221,34,68)
        assert unchanged==desktop_pixels(adjusted)
        keys('f9','r','alt-f4')
        assert unchanged==desktop_pixels(capture('imagem-reset'))
        keys('f9','p','s','alt-f4')
        stage('WALLPAPER SYSTEM')
        assert desktop_pixels(capture('sistema-retorno'))==desktop_pixels(ocean)
        keys('f9','left','left','alt-f4')
        print(label, 'WALLPAPER PIXELS PASS',hashlib.sha256(unchanged).hexdigest())
        keys('f1')
        capture('iniciar')
        type_text('nav\n')
        stage('WEB')
        local=capture('local')
        type_text(f'http://10.0.2.2:{port}/\n')
        stage('HTTP OK')
        remote=capture('http')
        assert local.crop((160,290,770,480)).tobytes()!=remote.crop((160,290,770,480)).tobytes()
        assert (101,255,154) in {c for _,c in remote.crop((160,260,875,600)).getcolors(100000)}

        qmp('set_link',name='placa',up=False)
        stage('NET DOWN')
        keys('ret')
        stage('HTTP OFFLINE',timeout=2)
        assert capture('desconectado').getpixel((776,747))==(255,85,93)
        qmp('set_link',name='placa',up=True)
        stage('NET LINK',2)
        keys('ret')
        stage('HTTP OK',2)
        keys('f9','tab','5')
        stage('NET DISABLED')
        capture('rede')
        command(f'web http://10.0.2.2:{port}/')
        stage('HTTP OFFLINE',2)
        keys('f9','tab','5')
        stage('NET LINK',3)

        command('limpar')
        keys('f8')
        stage('CODE')
        capture('codigo')
        keys('ctrl-f',*'print','ret')
        stage('EDITOR FOUND')
        search=capture('busca')
        assert (75,64,29) in {rgb for _,rgb in search.crop((130,180,875,580)).getcolors(1000000)}
        keys('esc','ctrl-g','3','ret')
        stage('EDITOR LINE')
        keys('x','ctrl-z','ctrl-y','ctrl-z')
        stage('EDITOR REDO')
        stage('EDITOR UNDO',2)
        keys('ctrl-s')
        keys('f11')
        stage('ZY DONE')
        capture('saida')
        keys('alt-right','f8','alt-left')
        stage('SNAP LEFT')
        stage('SNAP RIGHT')
        capture('programar')
        hmp("sendkey alt-tab 800")
        stage('PREVIEW')
        capture('alternar')
        time.sleep(.7)
        command('exe ola.exe')
        stage('PE EXIT')
        command('exe externo.exe')
        stage('PE EXIT',2)
        capture('console')
        keys('up','ret')
        stage('PE WRITE',3)
        keys('e','x','tab','spc',*'ola','dot',*'exe','ret')
        stage('PE EXIT',4)
        command('code loop.zy')
        type_text('while 1\ni=i+1\nend')
        keys('f11')
        stage('ZY COMPILED',2)
        keys('ctrl-tab')
        type_text('run demo.zy\n')
        stage('ZY DONE',2)
        capture('multitarefa')
        keys('ctrl-tab','ctrl-tab','ctrl-c')
        stage('ZY STOP')
        command('code erro.zy')
        type_text('print 2/0')
        keys('f11')
        stage('ZY ERROR')
        keys('f3')
        type_text('zyos')
        keys('ctrl-s')
        stage('ZYFS SAVED')
        note=capture('nota')
        # Posicionar o cursor entre "zy" e "os" com o mouse PS/2.
        for dx,dy in [(-100,-50)]*6+[(-31,-58)]:
            hmp(f"mouse_move {dx} {dy}")
            time.sleep(.08)
        hmp("mouse_button 1")
        time.sleep(.10)
        hmp("mouse_button 0")
        keys("x","ctrl-s")
        time.sleep(.25)
        assert b'zyxos\0' in disk.read_bytes()
        keys("backspace","right","right","ctrl-s")
        keys('f7')
        stage('TOOLS')
        capture('toolkit')
        keys('f4')
        capture('arquivos')
        keys('n','f4',*(['down']*7),'delete','n','delete','s')
        stage('ZYFS DELETE')
        keys('f5')
        capture('system')
        # Fecha as outras janelas para comparar o vidro sobre o mesmo fundo.
        keys(*(['alt-f4']*8))
        menu('seguranca')
        stage('SECURITY')
        keys('down')
        capture('seguranca')
        keys('alt-f4')
        keys('f9')
        initial=capture('temas')
        for name in ('cyber','oceano','ametista','pessoal'):
            keys('right')
            assert capture(name).getpixel((255,739))!=initial.getpixel((255,739))
        keys('ret',*'53bcfc','down','ret',*'f472b6','down','ret',*'071119','minus')
        stage('CUSTOM COLOR',4)
        assert capture('personalizado').getpixel((255,739))==(83,188,252)
        keys('right','g')
        solid=capture('opaco')
        keys('g')
        blurred=capture('vidro')
        assert solid.crop((170,200,350,580)).tobytes()!=blurred.crop((170,200,350,580)).tobytes()
        keys('g','tab','tab')
        stage('GAMES')
        capture('jogos')
        keys('tab')
        stage('ABOUT')
        about=capture('sobre')
        assert about.getpixel((849,280))==(0,0,0)
        assert (255,255,255) not in {rgb for _,rgb in about.crop((175,190,241,256)).getcolors(100000)}
        keys('f9','tab','1')
        stage("PREF",3)
        capture('config')
        keys('p','m')
        stage('WALLPAPER PHOTO',2)
        keys('f10','right','ret')
        stage('DESKTOP',2)
        stage('ZYFS RESTORED',2)
        stage('STYLE RESTORED')
        stage('PHOTO READY',2)
        assert unchanged==desktop_pixels(capture('imagem-reinicio'))
        keys('f9','p','s','alt-f4')
        stage('WALLPAPER SYSTEM',2)
        keys('f9','left')
        assert capture('cores-restauradas').getpixel((255,739))==(83,188,252)
        keys('right','alt-f4')
        keys('f3')
        saved=capture('restaurado')
        assert saved.crop((199,253,239,273)).tobytes()==note.crop((199,253,239,273)).tobytes()
        keys('f4')
        for _ in range(5):
            hmp("mouse_move -45 -92")
            time.sleep(.08)
        assert capture('hover').getpixel((588,150))==(255,206,50)
        hmp('mouse_move 0 80')
        time.sleep(.1)
        assert capture('projetos').getpixel((588,150))==(33,35,43)
        # X=625 Y=240. Arrastar o canto inferior direito do Explorador.
        for dx,dy in [(88,110)]*3:
            hmp(f"mouse_move {dx} {dy}")
            time.sleep(.09)
        hmp("mouse_button 1")
        time.sleep(.10)
        hmp("mouse_move -96 -63")
        time.sleep(.10)
        hmp("mouse_button 0")
        stage('RESIZE')
        resized=capture("redimensionar")
        assert resized.getpixel((799,202))==(255,206,50)
        assert resized.getpixel((895,202))!=(255,206,50)
        keys("alt-up")
        assert capture("maximizar").getpixel((1023,202))==(255,206,50)
        keys("alt-up","alt-f4")
        stage("EDIT",2)
        keys('f10','ret')
        assert vm.wait(timeout=5)==0
        stage("OFF")
        check_storage()
        data=disk.read_bytes()
        assert imported==data[257*512:]
        for offset in (512,129*512):
            head=data[offset:offset+16]
            magic,gen,crc,check=struct.unpack('<IIII',head)
            assert magic==0x3153595a and check==zlib.crc32(head[:12])
            body=data[offset+512:offset+512+49448]
            assert zlib.crc32(body)==crc
        newest=max((512,129*512),key=lambda o:struct.unpack_from('<I',data,o+4)[0])
        assert data[newest+512+32:newest+512+37]==b'zyos\0'
        assert struct.unpack_from('<II',data,newest+512)==(7,0)
        assert struct.unpack_from('<I',data,newest+20)[0]==zlib.crc32(data[newest+24:newest+112])
        assert struct.unpack_from('<IIII',data,newest+96)==(0x53bcfc,0xf472b6,0x071119,30)
        sock.close()
        stream.close()
        Path(f"build/{mode}.log").write_bytes(log.read_bytes())
        # Corromper somente a imagem descartável, depois de desligar a VM.
        probe_cmd=cmd[:]
        pos=probe_cmd.index("-qmp")
        probe_cmd[pos:pos+2]=["-monitor","stdio"]
        def probe(expected):
            log.unlink(missing_ok=True)
            with subprocess.Popen(probe_cmd,stdin=subprocess.PIPE,stdout=subprocess.DEVNULL) as guest:
                try:
                    stage('DESKTOP')
                    stage(mode)
                    stage(expected)
                    for k in ('f10','ret'):
                        guest.stdin.write(f'sendkey {k} 40\n'.encode())
                        guest.stdin.flush()
                        time.sleep(.15)
                    assert guest.wait(timeout=5)==0
                    stage('OFF')
                finally:
                    if guest.poll() is None: guest.kill()
        malformed=bytearray(data)
        malformed[258*512+10]^=1
        disk.write_bytes(malformed)
        probe("PHOTO INVALID")
        assert disk.read_bytes()==malformed
        damaged=bytearray(data)
        damaged[newest+512+32]^=1
        disk.write_bytes(damaged)
        probe("ZYFS RESTORED")
        assert disk.read_bytes()==damaged
        older=130*512-newest
        damaged[older+512+32]^=1
        disk.write_bytes(damaged)
        probe("ZYFS INVALID")
        assert disk.read_bytes()==damaged
        disk.write_bytes(bytes(len(data)))
        probe("RAM ONLY")
        assert disk.read_bytes()==bytes(len(data))
        disk.unlink()
        subprocess.run([sys.executable,'tools/disk.py',disk],check=True)
        probe("ZYFS NEW")
        assert b'demo.zy\0' in disk.read_bytes()
        print(mode,'OK')
    finally:
        if vm.poll() is None:
            vm.kill()
            vm.wait()
        if log.exists():
            Path(f"build/{label}-last.log").write_bytes(log.read_bytes())

class Handler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        page=b'<h1>HTTP / ZyOS</h1><p style="color:#65ff9a">Rede funcionando</p><p>virtio-net // IPv4 // TCP</p>'
        self.send_response(200)
        self.send_header('Content-Length',str(len(page)))
        self.end_headers()
        self.wfile.write(page)

if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument('--iso',type=Path,default=iso)
    parser.add_argument('--firmware',choices=['BIOS','UEFI'])
    args=parser.parse_args()
    iso=args.iso
    fingerprint=hashlib.sha256(iso.read_bytes()).hexdigest()
    print("ISO", fingerprint)
    with http.server.HTTPServer(('127.0.0.1',0),Handler) as server:
        threading.Thread(target=server.serve_forever,daemon=True).start()
        for boot in (False,True):
            if args.firmware and (args.firmware=='UEFI')!=boot: continue
            for offline in (True,False):
                with tempfile.TemporaryDirectory() as tmp:
                    test(boot,Path(tmp),server.server_port,offline)
        server.shutdown()
    assert hashlib.sha256(iso.read_bytes()).hexdigest()==fingerprint
    print("RESULT PASS",fingerprint)
