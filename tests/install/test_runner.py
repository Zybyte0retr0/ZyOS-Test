"""Protocol tests without KVM or credentials from a real installation."""
import base64
import io
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import runner


class RunnerTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.work = Path(temp.name)
        self.out = self.work / "out"
        self.out.mkdir()
        (self.out / "candidate.iso").touch()
        (self.work / "disk.qcow2").touch()
        fake = patch.object(runner, "OUT", self.out)
        fake.start()
        self.addCleanup(fake.stop)

    def test_disk_only(self):
        for firmware in ("bios", "uefi"):
            with patch("shutil.copyfile") as copy:
                live = runner.command(self.work, firmware, True)
                disk = runner.command(self.work, firmware, False)
                self.assertEqual(copy.call_count, int(firmware == "uefi"))
            for option in ("-kernel", "-initrd", "-cdrom", "-append", "-no-reboot"):
                self.assertIn(option, live)
                self.assertNotIn(option, disk)
            self.assertNotIn(".iso", " ".join(disk))
            self.assertIn("kvm", disk)
            self.assertEqual("VARS.fd" in " ".join(disk), firmware == "uefi")
            self.assertIn("virtio-blk-pci,drive=lab,serial=ZYOSLAB", disk)

    def test_no_arbitrary_capture(self):
        for page in (b"users", b"../password", b"finished"):
            (self.work / "images").write_bytes(page + b"\n" + base64.b64encode(b"x"))
            with self.assertRaises(RuntimeError):
                runner.collect_images(self.work, self.out)
        self.assertEqual(list(self.out.glob("*.png")), [])

    def test_private_output(self):
        serial = runner.Serial(None)
        serial.data = b"private\nLAB installed\r\n"
        with patch("sys.stdout", new_callable=io.StringIO) as log:
            self.assertEqual(serial.until("installed", 1), {"installed"})
        self.assertNotIn("private", log.getvalue())

    def test_vm_failure(self):
        serial = runner.Serial(None)
        serial.data = b"LAB ERROR guest line 12\nLAB installed\n"
        with self.assertRaises(RuntimeError):
            serial.until("installed", 1)


if __name__ == "__main__":
    unittest.main()
