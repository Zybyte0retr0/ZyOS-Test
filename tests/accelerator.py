"""Valide o KVM na identidade do laboratório, sem reutilizar resultados entre VMs."""
import fcntl
import json
import os
import stat
import subprocess

DEVICE = "/dev/kvm"
KVM_GET_API_VERSION = 0xAE00
KVM_CREATE_VM = 0xAE01


def _log(message):
    print(f"ZYACCEL {message}", flush=True)


def _run(args, **kwargs):
    try:
        result = subprocess.run(args, text=True, capture_output=True, timeout=10, **kwargs)
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise RuntimeError(f"{args[0]}: {exc}") from exc
    if result.returncode:
        raise RuntimeError(f"{args[0]} exit={result.returncode}: {result.stderr.strip()}")
    if result.stderr.strip():
        _log(result.stderr.strip())
    return result.stdout


def _diagnose():
    try:
        info = os.stat(DEVICE)
        _log(f"{DEVICE} {stat.filemode(info.st_mode)} uid={info.st_uid} gid={info.st_gid} "
             f"inode={info.st_ino} ctime_ns={info.st_ctime_ns} "
             f"rdev={os.major(info.st_rdev)}:{os.minor(info.st_rdev)} "
             f"read={os.access(DEVICE, os.R_OK, effective_ids=True)} "
             f"write={os.access(DEVICE, os.W_OK, effective_ids=True)}")
        acl = _run(["getfacl", "-cnep", DEVICE])
        _log("acl=" + " ".join(acl.split()))
    except (OSError, RuntimeError) as exc:
        _log(f"diagnóstico: {exc}")


def _open_kvm():
    try:
        return os.open(DEVICE, os.O_RDWR)
    except PermissionError as exc:
        if (os.environ.get("GITHUB_ACTIONS") != "true"
                or os.access(DEVICE, os.R_OK | os.W_OK, effective_ids=True)):
            raise
        _log(f"{exc} — reaplicando ACL do UID efetivo")
        _run(["sudo", "-n", "setfacl", "-m", f"u:{os.geteuid()}:rw", DEVICE])
        _diagnose()
        return os.open(DEVICE, os.O_RDWR)


def _probe_kvm():
    fd = _open_kvm()
    try:
        operation = "KVM_GET_API_VERSION"
        version = fcntl.ioctl(fd, KVM_GET_API_VERSION)
        if version != 12:
            raise RuntimeError(f"KVM_GET_API_VERSION={version}, esperado 12")
        operation = "KVM_CREATE_VM"
        os.close(fcntl.ioctl(fd, KVM_CREATE_VM, 0))
    except OSError as exc:
        raise RuntimeError(f"{operation}: {exc}") from exc
    finally:
        os.close(fd)
    # -S inicializa a máquina e a CPU sem executar firmware ou acessar discos.
    commands = ("qmp_capabilities", "query-kvm", "quit")
    output = _run(["qemu-system-x86_64", "-nodefaults", "-machine", "q35",
                   "-accel", "kvm", "-cpu", "host", "-display", "none", "-S",
                   "-qmp", "stdio"],
                  input="".join(json.dumps({"execute": cmd}) + "\n" for cmd in commands))
    try:
        replies = [json.loads(line) for line in output.splitlines() if line.strip()]
    except ValueError as exc:
        raise RuntimeError(f"QMP inválido: {output}") from exc
    if not any(reply.get("return", {}).get("enabled") is True for reply in replies):
        raise RuntimeError(f"query-kvm sem aceleração ativa: {output}")
    # Também detecta perda de acesso provocada pelo encerramento da própria sonda.
    os.close(_open_kvm())


def select_accelerator(require_kvm=False):
    """Chamar imediatamente antes de cada Popen, inclusive a partir do segundo boot."""
    try:
        _log(f"pid={os.getpid()} {_run(['id']).strip()} "
             f"euid={os.geteuid()} egid={os.getegid()} "
             + " ".join(f"{ns}={os.readlink('/proc/self/ns/' + ns)}"
                        for ns in ("user", "mnt", "pid")))
    except (OSError, RuntimeError) as exc:
        _log(f"diagnóstico de identidade: {exc}")
    _diagnose()
    try:
        _probe_kvm()
    except (RuntimeError, OSError) as exc:
        if require_kvm:
            _log(f"BLOQUEADO KVM obrigatório: {exc}")
            raise RuntimeError(f"BLOQUEADO KVM obrigatório: {exc}") from exc
        _log(f"accel=tcg KVM indisponível: {exc}")
        return "tcg"
    _log("accel=kvm API=12 CREATE_VM=ok query-kvm=enabled")
    return "kvm"
