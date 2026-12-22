"""Boot USB em QEMU. A extração UEFI simula a cópia de arquivos, sem executar o Rufus."""
import argparse
import hashlib
import os
from pathlib import Path
import subprocess
import tempfile
import time


def extract_efi(iso, tmp):
    """A imagem FAT32 nova não herda o MBR, o catálogo El Torito ou a ESP original."""
    executable = tmp / "BOOTX64.EFI"
    image = tmp / "extraida.img"
    subprocess.run(["xorriso", "-osirrox", "on", "-indev", iso,
                    "-extract", "/EFI/BOOT/BOOTX64.EFI", executable], check=True)
    subprocess.run(["mformat", "-i", image, "-C", "-F", "-T", "131072", "::"], check=True)
    subprocess.run(["mmd", "-i", image, "::/EFI", "::/EFI/BOOT"], check=True)
    subprocess.run(["mcopy", "-i", image, executable, "::/EFI/BOOT/"], check=True)
    return image


def boot(image, firmware, mode):
    share = Path(os.environ.get("SYS", "/usr")) / "share"
    folder = Path(__file__).resolve().parents[1] / "dist/testes" / firmware
    folder.mkdir(parents=True, exist_ok=True)
    debug = folder / f"usb-{mode}.debug.txt"
    debug.write_bytes(b"")
    args = [
        "qemu-system-x86_64", "-L", str(share / "seabios"), "-L", str(share / "qemu"),
        "-machine", "pc", "-accel", "tcg", "-m", "64", "-nic", "none", "-no-reboot",
        "-display", "none", "-vga", "std", "-monitor", "stdio", "-debugcon", f"file:{debug}",
        "-device", "qemu-xhci,id=xhci",
        "-drive", f"if=none,id=stick,format=raw,readonly=on,file={str(image).replace(',', ',,')}",
        "-device", "usb-storage,bus=xhci.0,drive=stick,removable=on,bootindex=1",
    ]
    if firmware == "UEFI":
        for part, flag in [("CODE", "readonly"), ("VARS", "snapshot")]:
            args += ["-drive", f"if=pflash,format=raw,{flag}=on,file={share}/OVMF/OVMF_{part}_4M.fd"]
    with subprocess.Popen(args, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL) as vm:
        try:
            deadline = time.monotonic() + 45
            while b"DESKTOP_READY" not in debug.read_bytes().splitlines():
                if vm.poll() is not None or time.monotonic() > deadline:
                    raise RuntimeError(f"USB {firmware} {mode} sem desktop: {debug.read_bytes()[-500:]}")
                time.sleep(.04)
            for key in ("f10", "ret"):
                vm.stdin.write(f"sendkey {key} 40\n".encode())
                vm.stdin.flush()
                time.sleep(.15)
            expected = ["KERNEL_ENTERED", firmware, "VIDEO_READY", "INPUT_READY",
                        "STORAGE_VOLATILE", "DESKTOP_READY", "OFF"]
            rc = vm.wait(timeout=8)
            log = debug.read_text(errors="replace").splitlines()
            if rc or [line for line in log if line in expected] != expected or "PANIC" in log:
                raise RuntimeError(f"USB {firmware} {mode}, saída {rc}: {log[-30:]}")
            print("PASS USB", mode, *expected, flush=True)
        finally:
            if vm.poll() is None:
                vm.kill()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--firmware", choices=["BIOS", "UEFI"], required=True)
    parser.add_argument("--iso", type=Path, required=True)
    args = parser.parse_args()
    iso = args.iso.resolve()
    if not iso.is_file():
        parser.error("Informe um arquivo ISO regular.")
    digest = hashlib.sha256(iso.read_bytes()).hexdigest()
    print(iso.name, digest, flush=True)
    boot(iso, args.firmware, "raw")
    if args.firmware == "UEFI":
        with tempfile.TemporaryDirectory() as tmp:
            boot(extract_efi(iso, Path(tmp)), args.firmware, "fat32")
    if hashlib.sha256(iso.read_bytes()).hexdigest() != digest:
        raise RuntimeError("A ISO mudou durante os testes USB.")
    print("USB PASS", digest)


if __name__ == "__main__":
    main()
