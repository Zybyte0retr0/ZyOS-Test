"""Exercise the guest's UEFI checks without touching host EFI variables."""
from pathlib import Path
import subprocess
import tempfile
import unittest


GUEST = Path(__file__).with_name("installed").read_text()
CHECK = GUEST.split("    esp=/boot/efi\n", 1)[1].split("    core=", 1)[0]
GUID = "10abcde0-8645-4234-9999-221031a455aa"
PATH = r"\EFI\ZyOS\grubx64.efi"
ENTRY = f"Boot000A* ZyOS\tHD(1,GPT,{GUID},0x800,0x100000)/File({PATH})"
FILES = ("EFI/ZyOS/grubx64.efi", "EFI/BOOT/BOOTX64.EFI")


class EFITests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.esp = Path(temp.name)
        for file in FILES:
            path = self.esp / file
            path.parent.mkdir(parents=True)
            path.write_bytes(b"loader")

    def check(self, entries=ENTRY, status=0, mount="/dev/vda1 vfat", read=0):
        (self.esp / "entries").write_text(entries + "\n")
        script = '''
set -euo pipefail
export LC_ALL=C
esp=$1
mark() { echo "LAB $*"; }
findmnt() { [[ $* == "-nro SOURCE,FSTYPE -M $esp" ]] && echo "$mount"; }
lsblk() { [[ $* == "-nro PARTUUID /dev/vda1" ]] && echo "$guid"; }
efibootmgr() { [[ $* == -v ]] && cat "$esp/entries" || return 2; return "$read_status"; }
if [[ $read_status == 127 ]]; then unset -f efibootmgr; PATH=$esp; fi
'''
        # In the missing-command case only efibootmgr should be unresolvable.
        result = subprocess.run(
            ["bash", "-c", script + CHECK, "test", self.esp],
            env={"guid": GUID, "mount": mount, "read_status": str(read)},
            text=True, capture_output=True, timeout=10)
        self.assertEqual(result.returncode, status, result)
        self.assertEqual("LAB efi-loaders" in result.stdout, status == 0)

    def test_active_entry(self):
        self.check()
        self.check(ENTRY.replace(f"File({PATH})", PATH.lower()))

    def test_invalid_entry(self):
        for invalid in ("BootOrder: 000A", ENTRY.replace("*", " "),
                        ENTRY.replace("ZyOS", "ZyOS-old", 1),
                        ENTRY.replace(PATH, PATH + ".bak"),
                        ENTRY.replace(GUID, "0" * 36),
                        ENTRY.replace("HD(1", "HD(2")):
            with self.subTest(invalid=invalid):
                self.check(invalid, 1)

    def test_unavailable_or_failed_read_after_valid_output(self):
        self.check(status=127, read=127)
        self.check(status=5, read=5)

    def test_mount(self):
        for mount in ("", "/dev/vdb1 vfat", "/dev/vda1 ext4"):
            self.check(status=1, mount=mount)

    def test_missing_or_empty_loader(self):
        for file in FILES:
            path = self.esp / file
            path.unlink()
            self.check(status=1)
            path.touch()
            self.check(status=1)
            path.write_bytes(b"loader")

    def test_sigpipe_and_large_output(self):
        entries = "\n".join(f"Boot{i:04X}* Other\t" + "X" * 512 for i in range(100, 8200))
        data = ENTRY + "\n" + entries
        output = subprocess.check_output(
            ["bash", "-o", "pipefail", "-c",
             'cat | grep -qi ZyOS; echo "$?" "${PIPESTATUS[@]}"'],
            input=data, text=True, timeout=10)
        self.assertEqual(output.strip(), "141 141 0")
        self.check(data)
        self.check(entries + "\n" + ENTRY)
        self.check(entries, 1)


if __name__ == "__main__":
    unittest.main()
