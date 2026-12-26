"""Validate the static Black Glass inputs and generated outputs frozen at 42fa648."""
from hashlib import sha256
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MANIFEST = ROOT / "tests/next/black-glass.sha256"
PIN = "fbf3a92080e34a3ff428a546c82ccf1c9eddced09d8bb7b396d7433079244735"


def visual_files(root):
    # Include both inputs and generated files, plus the installed welcome/login,
    # boot, panel, branding and application views outside the theme generator.
    names = {"apps/overlay/usr/lib/zyos-dev/center.py", "desktop/activate.sh"}
    for folder in ("assets", "boot", "desktop/overlay", "desktop/theme", "desktop/glass",
                   "apps/overlay/usr/share"):
        for path in (root / folder).rglob("*"):
            if "__pycache__" not in path.parts and (path.is_file() or path.is_symlink()):
                names.add(path.relative_to(root).as_posix())
    for path in (root / "linux/calamares").rglob("*"):
        if path.suffix in {".qml", ".svg", ".png", ".qss"}:
            names.add(path.relative_to(root).as_posix())
    return names


def check(root):
    data = MANIFEST.read_bytes()
    if sha256(data).hexdigest() != PIN:
        raise SystemExit("Manifesto Black Glass diferente da referência da Alpha 5")
    reference = dict(line.split("  ", 1)[::-1] for line in data.decode().splitlines())
    files = visual_files(root)
    errors = sorted(files.symmetric_difference(reference))
    for name in files.intersection(reference):
        path = root / name
        if path.is_symlink() or not path.is_file() or sha256(path.read_bytes()).hexdigest() != reference[name]:
            errors.append(name)
    if errors:
        raise SystemExit("Divergência do Black Glass da Alpha 5:\n" + "\n".join(errors))
    print(f"Black Glass · {len(reference)} arquivos idênticos a 42fa648")


if __name__ == "__main__":
    check(ROOT)
