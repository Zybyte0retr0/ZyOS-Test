"""Run the installer and boot only its disposable disk, retaining OVMF state."""
import base64
import json
import socket
import os
from pathlib import Path
import re
import select
import shutil
import subprocess
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from accelerator import select_accelerator

OUT = Path("out/next")
GRAPHICAL_STAGES = {"greeter-ready", "auth-accepted", "wayland-created", "user-bus",
                    "compositor-ready", "plasma-loaded", "session-responsive", "desktop-ready",
                    "screen-locked", "screen-unlocked"}
PAGES = ("welcome", "keyboard", "partition", "summary", "finished")
LIVE = ("boot=live components username=zyos hostname=zyos locales=pt_BR.UTF-8 "
        "keyboard-layouts=br keyboard-model=abnt2 live-config.nocomponents=sudo,policykit "
        "systemd.unit=multi-user.target quiet noeject noprompt")


def collect_images(work, dest):
    source = work / "images"
    if not source.exists() or source.stat().st_size > 64 * 1024 * 1024:
        return
    lines = source.read_bytes().splitlines()
    for title, encoded in zip(lines[::2], lines[1::2]):
        if title.decode("ascii") not in PAGES:
            raise RuntimeError("Página de captura desconhecida")
        data = base64.b64decode(encoded, validate=True)
        if not data.startswith(b"\x89PNG\r\n\x1a\n") or data[-8:-4] != b"IEND":
            raise RuntimeError("Captura PNG incompleta")
        (dest / (title.decode("ascii") + ".png")).write_bytes(data)


def command(work, firmware, live, accel):
    cpu = {"kvm": "host", "tcg": "max"}[accel]
    # QEMU accepts suboptions after commas. Never interpret a path as flags.
    if "," in str(work) or not work.is_absolute():
        raise ValueError("TMPDIR incompatível com o QEMU")
    disk = work / "disk.qcow2"
    if disk.is_symlink() or not disk.is_file():
        raise ValueError("Esperado disco de teste regular")
    args = ["qemu-system-x86_64", "-nodefaults", "-machine", "q35", "-accel", accel,
            "-cpu", cpu, "-m", "4096", "-smp", "2", "-display", "none",
            "-device", "virtio-vga", "-monitor", "none", "-serial", "stdio",
            "-smbios", "type=1,product=ZyOS-Install-QA",
            "-drive", f"file={disk},if=none,id=lab,format=qcow2",
            "-device", "virtio-blk-pci,drive=lab,serial=ZYOSLAB"]
    if firmware == "uefi":
        folder = Path("/usr/share/OVMF")
        nvram = work / "VARS.fd"
        if live:
            shutil.copyfile(folder / "OVMF_VARS_4M.fd", nvram)
        args += ["-drive", f"if=pflash,format=raw,readonly=on,file={folder}/OVMF_CODE_4M.fd",
                 "-drive", f"if=pflash,format=raw,file={nvram}"]
    if live:
        iso, = OUT.glob("*.iso")
        if "," in str(iso) or not iso.is_file():
            raise ValueError("ISO inválida")
        args += ["-no-reboot", "-nic", "none", "-cdrom", str(iso),
                 "-kernel", str(OUT / "tree/live/vmlinuz"), "-initrd", str(work / "ram.img"),
                 "-append", LIVE + (" zyoslab_tcg=1" if accel == "tcg" else ""), "-device", "virtio-serial-pci",
                 "-chardev", f"file,id=images,path={work}/images",
                 "-device", "virtserialport,chardev=images,name=zy-images"]
    else:
        args += ["-nic", "user,model=virtio-net-pci",
                 "-device", "qemu-xhci,id=x", "-device", "usb-tablet,bus=x.0",
                 "-qmp", f"unix:{work}/monitor,server=on,wait=off"]
    return args


def ppm(frame):
    header, dimensions, depth, pixels = frame.split(b"\n", 3)
    width, height = map(int, dimensions.split())
    if (header, depth) != (b"P6", b"255") or len(pixels) != 3 * width * height:
        raise ValueError("Quadro inválido")
    return width, height, pixels


def dominant(frame):
    _, _, pixels = ppm(frame)
    diffs = [pixels[i] - pixels[i+2] for i in range(0, len(pixels), 3*137)]
    return sum(diffs) / len(diffs)


def send_chord(request, keys):
    # One ordered press/release sequence. send-key's virtual-time release
    # timer can still be pending when the next host sleep expires under TCG.
    events = [dict(type="key", data=dict(down=down, key=dict(type="qcode", data=k)))
              for down, order in ((True, keys), (False, reversed(keys))) for k in order]
    request("input-send-event", events=events)


def password_field(frame):
    """Find Breeze's empty password box below the centered account name."""
    width, height, pixels = ppm(frame)
    mid = width // 2
    if width < 640:
        return None
    # The placeholder occupies the left edge of a long, nearly black box.
    # Ignore the caret and the first glyph, where a single masked probe lands.
    for y in range(height//2, 4*height//5 - 16, 3):
        row = 3 * (y * width + mid)
        if max(pixels[row-240:row+240:9]) > 32:
            continue
        points = [3*(j*width+mid+i)+1 for j in range(y, y+12)
                  for i in range(-119, -89)]
        if sum(pixels[i] > 90 for i in points) > 50:
            return (width, height, y+6, points)
    return None


def focus_greeter(request, read_frame, scale, capture=None):
    end = time.monotonic() + 12 * scale
    while not (field := password_field(read_frame())):
        if time.monotonic() >= end:
            raise RuntimeError("Campo do SDDM ausente")
        time.sleep(.25)
    print("LAB greeter-visible")
    if capture:
        capture("login")
    width, height, y, points = field
    request("input-send-event", events=[
        dict(type="abs", data=dict(axis="x", value=16384)),
        dict(type="abs", data=dict(axis="y", value=32767*y//height))])
    for down in (True, False):
        time.sleep(.1 * scale)
        request("input-send-event", events=[dict(type="btn", data=dict(button="left", down=down))])
    time.sleep(.1 * scale)
    # Non-secret probe. Require disappearance AND return of the placeholder.
    for key, empty in (("x", False), ("backspace", True)):
        send_chord(request, [key])
        end = time.monotonic() + 4 * scale
        while True:
            time.sleep(.15)
            w, h, pixels = ppm(read_frame())
            if (w, h) != (width, height):
                raise RuntimeError("Resolução alterada durante a sincronização")
            bright = sum(pixels[i] > 90 for i in points)
            if (bright > 50 if empty else bright < 8):
                break
            if time.monotonic() >= end:
                raise RuntimeError("SDDM sem resposta ao teste de foco")
    print("LAB greeter-interactive")


class Display:
    """QMP over a private socket. No frame is taken while a password is entered."""
    def __init__(self, work, dest, scale=1):
        self.scale = scale
        self.work = work
        self.dest = dest

    def transition(self, request, capture):
        # Two seconds on a freshly installed, empty desktop. The caller only
        # reaches this point after the lock process has exited, before any
        # personal applications are started. Do not include authentication.
        timeline = []
        start = time.monotonic()
        while not timeline or time.monotonic() - start < 2.2:
            shot = self.work / f"land-{len(timeline):02d}.ppm"
            request("screendump", filename=str(shot))
            timeline.append((time.monotonic(), shot))
            time.sleep(.055)
        capture("settled")
        if len(timeline) < 4:
            raise RuntimeError("Poucos quadros para a transição")
        # Record actual sampling intervals, never infer a target system FPS.
        with (self.work / "frames.txt").open("w") as index:
            for i, (when, shot) in enumerate(timeline):
                print("file", shot.name, file=index)
                if i < len(timeline) - 1:
                    print("duration", timeline[i+1][0] - when, file=index)
        subprocess.run(["ffmpeg", "-nostdin", "-loglevel", "error", "-y", "-f", "concat",
                        "-i", "frames.txt", "-an", "-vf", "scale=960:-2", "-pix_fmt", "yuv420p",
                        "-c:v", "libx264", "-crf", "19", "-movflags", "+faststart", "transition.mp4"],
                       cwd=self.work, check=True, timeout=25)
        shutil.copyfile(self.work / "transition.mp4", self.dest / "transition.mp4")
        print(f"LAB scene-frames {len(timeline)}")

    def handle(self, label, password):
        if label in ("session-responsive", "screen-unlocked", "motion-unlocked") and hasattr(self, "submitted"):
            print(f"LAB {label}-observed-ms {round((time.monotonic()-self.submitted)*1000)}")
        # For scene-locked-1 a rejected input is still on screen. Do not
        # sample any frame after submitting keys until logind confirms release.
        scene = re.fullmatch(r"scene-(locked|open)-(\d+)", label)
        if scene and scene[1] == "open":
            print(f"LAB scene-time {scene[2]} ms={round((time.monotonic()-self.submitted)*1000)}")
            if scene[2] != "2":
                return
        page = label in {"show-editor", "show-energy", "show-settings", "show-widgets"}
        loop = label in ("desktop-loop", "desktop-resized")
        if not loop and not page and not scene and label != "scene-negative" and label not in ("greeter-ready", "desktop-ready", "screen-locked", "motion-locked", "corrupt-locked", "absent-locked"):
            return
        with socket.socket(socket.AF_UNIX) as sock:
            sock.settimeout(10)
            sock.connect(str(self.work / "monitor"))
            with sock.makefile("rb") as stream:
                def request(name, **args):
                    sock.sendall(json.dumps(dict(execute=name, arguments=args)).encode() + b"\n")
                    while True:
                        reply = json.loads(stream.readline())
                        if "error" in reply:
                            raise RuntimeError("Erro do QMP em " + name)
                        if "return" in reply:
                            return

                if "QMP" not in json.loads(stream.readline()):
                    raise RuntimeError("Sem saudação QMP")
                request("qmp_capabilities")
                def capture(name):
                    frame = self.work / (name + ".png")
                    request("screendump", filename=str(frame), format="png")
                    shutil.copyfile(frame, self.dest / frame.name)

                if page:
                    capture(label[5:])
                    return
                if scene and scene[1] == "open":
                    # Only after the greeter exited and labuser is unlocked.
                    capture("cinema")
                    self.transition(request, capture)
                    return
                if label == "scene-negative":
                    capture("locked")
                    send_chord(request, ["backspace"])
                    time.sleep(.5)
                    send_chord(request, ["x"])
                    send_chord(request, ["ret"])
                    return
                if label == "greeter-ready":
                    path = self.work / "probe.ppm"

                    def read_frame():
                        request("screendump", filename=str(path))
                        return path.read_bytes()

                    try:
                        focus_greeter(request, read_frame, self.scale, capture)
                    finally:
                        path.unlink(missing_ok=True)
                if label == "desktop-ready":
                    capture("desktop")
                if loop or label == "motion-locked":
                    path = self.work / "private.ppm"
                    samples = []
                    try:
                        for _ in range(18 * self.scale):
                            request("screendump", filename=str(path))
                            raw = path.read_bytes()
                            size = ppm(raw)[:2]
                            delta = dominant(raw)
                            if abs(delta) > 25:
                                samples.append(delta > 0)
                            if sum(a != b for a, b in zip(samples, samples[1:])) >= 2:
                                break
                            time.sleep(.16)
                    finally:
                        path.unlink(missing_ok=True)
                    if sum(a != b for a, b in zip(samples, samples[1:])) < 2:
                        raise RuntimeError("Não foi confirmado o loop de vídeo no bloqueio")
                    if loop:
                        if label == "desktop-loop":
                            self.initial_size = size
                        elif size == self.initial_size:
                            raise RuntimeError("O monitor virtual não mudou de resolução")
                        print(f"LAB recovery-{label} {size[0]}x{size[1]} frames-confirmed")
                        return
                    print("LAB motion-frames-confirmed")
                if label != "desktop-ready":
                    if scene or label in ("screen-locked", "motion-locked", "corrupt-locked", "absent-locked"):
                        send_chord(request, ["backspace"])
                        time.sleep(.5 * self.scale)
                    for keys in key_sequence(password):
                        if keys == ["ret"]:
                            self.submitted = time.monotonic()
                        send_chord(request, keys)
                        time.sleep(.06 * self.scale)
                    print("LAB auth-submitted" if label == "greeter-ready" else "LAB unlock-submitted")


def key_sequence(password):
    """Use only key positions shared by br (ABNT2) and us."""
    shifted = {"!": "1", "@": "2"}
    for char in password.decode("ascii"):
        if char in shifted or char.isupper():
            yield ["shift", shifted.get(char, char.lower())]
        elif char.isalnum():
            yield [char]
        else:
            raise ValueError("Caractere fora do mapa de teste")
    yield ["ret"]


class Serial:
    """Keep raw serial traffic in memory only. Emit test milestones exclusively."""
    def __init__(self, vm, accel="kvm"):
        self.accel = accel
        self.scale = 4 if accel == "tcg" else 1
        self.vm = vm
        self.data = b""
        self.started = self.boot_start = time.monotonic()

    def send(self, data):
        self.vm.stdin.write(data + b"\r")
        self.vm.stdin.flush()

    def expect(self, pattern, label, timeout=None):
        if timeout is None:
            timeout = 40 * self.scale
        end = time.monotonic() + timeout
        while True:
            match = re.search(pattern, self.data)
            if match:
                self.data = self.data[match.end():]
                return match
            remaining = end - time.monotonic()
            if remaining <= 0 or not select.select([self.vm.stdout], [], [], remaining)[0]:
                raise RuntimeError("Tempo esgotado em " + label)
            data = os.read(self.vm.stdout.fileno(), 65536)
            if not data:
                raise RuntimeError("A VM encerrou em " + label)
            self.data = self.data[-65536:] + data

    def until(self, target, timeout, on_marker=None):
        end = time.monotonic() + timeout * self.scale
        seen = set()
        while True:
            match = self.expect(rb"LAB ([A-Za-z0-9 ._=+/-]{1,110})\r*\n", target,
                                end - time.monotonic())
            line = match[1].decode("ascii")
            print(f"{time.monotonic() - self.started:.1f}s LAB {line}")
            if line.startswith(("ERROR", "pilot ERROR")):
                raise RuntimeError("Falha na VM ao verificar " + target)
            if on_marker and line not in seen:
                on_marker(line)
            seen.add(line)
            if line == target:
                return seen

    def login(self, password, first):
        self.expect(rb"login:\s*", "getty", 240 * self.scale)
        print(f"LAB getty boot-seconds={time.monotonic() - self.boot_start:.1f}")
        self.send(b"labuser")
        self.expect(rb"(?i)(password|senha):", "autenticação")
        self.send(password)
        self.expect(rb"\$ ", "shell")
        self.send(b"stty -echo; export LC_ALL=C; printf 'READY-%s\\n' QA")
        self.expect(rb"READY-QA", "shell sem eco")
        self.send(b"sudo -k; sudo -p 'AUTH-QA:' -v && echo SUDO-VALID")
        self.expect(rb"AUTH-QA:", "sudo -v")
        if first:
            self.send(b"incorrect-" + password)
            self.expect(rb"AUTH-QA:", "rejeição da senha incorreta")
            print("LAB sudo-wrong-password-rejected")
        self.send(password)
        self.expect(rb"SUDO-VALID", "sudo -v autenticado")
        self.send(b'test "$(sudo -n whoami)" = root && test "$(sudo -n -i id -u)" = 0 && echo SUDO-OK')
        self.expect(rb"SUDO-OK", "sudo whoami e sudo -i")
        if first:
            self.send(b"su - -c 'id -u' || echo SU-REJECTED")
            self.expect(rb"Password:", "su -")
            self.send(password)
            self.expect(rb"su: Authentication failure\r*\nSU-REJECTED", "su com root bloqueado")
            print("LAB su-locked-rejected")


def installed(tty, password, firmware, cycles, display):
    # The short matrix also needs a real reboot to prove widget persistence.
    stages = ["first", "update", "default", "widgets"] + ["cycle"] * max(0, cycles-1)
    boot_ids = set()
    blocked = False
    index = 0
    while index < len(stages):
        stage = stages[index]
        cycle = index - stages.index("widgets") + 1 if stage in ("widgets", "cycle") else 0
        print(f"Boot {index + 1}, {stage} firmware={firmware} accel={tty.accel} cycle={cycle}")
        tty.login(password, index == 0)
        following = stages[index + 1] if index + 1 < len(stages) else "off"
        # The update may discover a second kernel. Try that entry on the next boot.
        next_arg = "alternate" if stage == "update" else following
        tty.send(f"sudo -n ZYOS_ACCEL={tty.accel} /usr/local/sbin/zyos-lab {stage} {next_arg} {firmware}".encode())
        if stage in ("default", "widgets", "cycle"):
            seen = tty.until("done", 330, lambda event: display.handle(event, password))
            if not GRAPHICAL_STAGES <= seen:
                raise RuntimeError("Sessão gráfica incompleta")
            if stage == "default":
                for name in ("zynsole", "zyscript", "zyrchives", "chromium"):
                    if f"window-ok {name}" not in seen:
                        raise RuntimeError(f"Janela sem resposta confirmada: {name}")
            if stage == "widgets" and "widget-persisted-removed" not in seen:
                raise RuntimeError("Persistência de widget não confirmada")
            if following == "widgets" and not {"motion-prepared", "motion-locked", "motion-unlocked", "motion-restored"} <= seen:
                raise RuntimeError("Teste de personalização incompleto")
        else:
            seen = tty.until("done", 1800 if stage == "update" else 120)
        ids = {s for s in seen if s.startswith("boot-id ")}
        if len(ids) != 1 or ids & boot_ids:
            raise RuntimeError("Reinicialização não confirmada")
        boot_ids.update(ids)
        if stage == "update":
            blocked = any(s.startswith("BLOCKED apt-index ") for s in seen)
        if stage == "update" and not blocked and "no-alternate-available" not in seen:
            stages[index + 1:index + 1] = ["alternate", "original"]
        print(f"LAB boot-complete boot={index+1} cycle={cycle} exit=0")
        tty.boot_start = time.monotonic()
        index += 1
    print(f"LAB boots-confirmed {len(boot_ids)}")
    return blocked


def sessions(tty, password, display, version):
    boot_ids = set()
    for run in range(1, 5):
        print(f"PAIR alpha={version} boot={run} accel={tty.accel}")
        tty.login(password, run == 1)
        following = 'off' if run == 4 else 'session'
        tty.send(f"sudo -n /usr/local/sbin/zyos-lab session {following} bios".encode())
        seen = tty.until("done", 330, lambda event: display.handle(event, password))
        ids = {s for s in seen if s.startswith("boot-id ")}
        if len(ids) != 1 or ids & boot_ids or not (GRAPHICAL_STAGES | {"services-ok"}) <= seen:
            raise RuntimeError("Sessão pareada incompleta")
        boot_ids.update(ids)
        tty.boot_start = time.monotonic()


def recovery_test(tty, password, display):
    tty.login(password, True)
    tty.send(b"sudo -n /usr/local/sbin/zyos-lab session recovery bios")
    seen = tty.until("done", 300, lambda event: display.handle(event, password))
    required = GRAPHICAL_STAGES | {"show-widgets", "desktop-loop", "desktop-resized", "recovery-automatic", "motion-locked",
        "motion-unlocked", "corrupt-locked", "corrupt-unlocked", "recovery-corrupt",
        "absent-locked", "absent-unlocked", "recovery-absent", "recovery-clean", "services-ok"}
    if not required <= seen:
        raise RuntimeError("Recuperação incompleta " + str(sorted(required - seen)))


def motion_stress(tty, password, display):
    tty.login(password, True)
    tty.send(b"sudo -n /usr/local/sbin/zyos-lab session motion bios")
    seen = tty.until("done", 900, lambda event: display.handle(event, password))
    passes = [int(line.split()[1]) for line in seen if line.startswith("scene-pass ")]
    if sorted(passes) != list(range(1, 31)) or not {"scene-rejected", "services-ok",
            "auth-accepted", "wayland-created", "session-responsive", "screen-unlocked"} <= seen:
        raise RuntimeError("Teste cinematográfico incompleto")


def main(firmware, work):
    stress = os.getenv("ZYOS_MOTION_QA") == "1"
    recovery = os.getenv("ZYOS_RECOVERY_QA") == "1"
    if (stress or recovery) and firmware != "bios":
        raise ValueError("Cenário de bloqueio exige o firmware BIOS")
    pair = os.getenv("ZYOS_PAIR")
    if pair and (pair not in ("5", "6", "7") or firmware != "bios"):
        raise ValueError("Comparação instalada inválida")
    if firmware not in ("bios", "uefi"):
        raise ValueError("Firmware inválido")
    cycles = int(os.getenv("ZYOS_REBOOTS", "0"))
    if not 0 <= cycles <= 20:
        raise ValueError("ZYOS_REBOOTS deve ser de 0 a 20")
    dest = OUT / ("install-" + firmware)
    for page in (*PAGES, "login", "desktop"):
        (dest / (page + ".png")).unlink(missing_ok=True)
    password = (work / "ram/lab/password").read_bytes().strip()
    for live in (True, False):
        accel = select_accelerator(require_kvm=bool(pair) or stress or recovery)
        print(f"QEMU {accel} {firmware}", "Live offline" if live else "instalado sem ISO")
        args = command(work, firmware, live, accel)
        with subprocess.Popen(args, stdin=subprocess.PIPE, stdout=subprocess.PIPE) as vm:
            tty = Serial(vm, accel)
            try:
                if live:
                    seen = tty.until("installed", 900)
                    summary = "summary-alpha5" if pair == "5" else "summary-ok"
                    if not {"driver", "erase-new-qcow2", summary, "finished"} <= seen:
                        raise RuntimeError("Etapas do instalador ausentes")
                elif recovery:
                    recovery_test(tty, password, Display(work, dest, tty.scale))
                    blocked = False
                elif stress:
                    motion_stress(tty, password, Display(work, dest, tty.scale))
                    blocked = False
                elif pair:
                    sessions(tty, password, Display(work, dest, tty.scale), pair)
                    blocked = False
                else:
                    blocked = installed(tty, password, firmware, cycles, Display(work, dest, tty.scale))
                if vm.wait(timeout=150 * tty.scale):
                    raise RuntimeError("Falha ao desligar a VM")
            finally:
                if vm.poll() is None:
                    vm.kill()
                    vm.wait()
                if live:
                    collect_images(work, dest)
        if live and not all((dest / (p + ".png")).exists() for p in PAGES):
            raise RuntimeError("Capturas ausentes")
    if blocked:
        raise RuntimeError("BLOCKED atualização dos índices APT na VM")
    if recovery:
        print("ZYOS_RECOVERY_PASS")
    elif stress:
        print("ZYOS_MOTION_PASS 30")
    elif pair:
        print("PAIR pass", pair)
    else:
        print("ZYOS_INSTALL_PASS", firmware)


if __name__ == "__main__":
    main(sys.argv[1], Path(sys.argv[2]))
