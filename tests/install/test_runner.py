"""Protocol tests without KVM or credentials from a real installation."""
import base64
import io
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock, patch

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

    def test_keyboard_special_characters(self):
        self.assertEqual(list(runner.key_sequence(b'A1!@x')),
                         [['shift', 'a'], ['1'], ['shift', '1'], ['shift', '2'], ['x'], ['ret']])
        with self.assertRaises(ValueError):
            list(runner.key_sequence(b'~'))

    def test_reboots_require_new_boot_id(self):
        tty = Mock()
        tty.until.return_value = {'boot-id old'}
        with patch("sys.stdout", new_callable=io.StringIO), self.assertRaisesRegex(
                RuntimeError, "Reinicialização"):
            runner.installed(tty, b"", "bios", 0, Mock())

    def test_reboot_plan(self):
        for alternate in (False, True):
            tty = Mock()
            stages = ["first", "update"] + (["alternate", "original"] if alternate else [])
            stages += ["default"] + ["cycle"] * 20
            reports = [{"boot-id " + str(i)} for i in range(len(stages))]
            if not alternate:
                reports[1].add("no-alternate-available")
            reports[stages.index("default")].update(
                ("greeter-ready", "desktop-ready", "screen-locked", "screen-unlocked"))
            tty.until.side_effect = reports
            with patch("sys.stdout", new_callable=io.StringIO):
                runner.installed(tty, b"", "uefi", 20, Mock())
            commands = [args[0][0].decode().split() for args in tty.send.call_args_list]
            self.assertEqual([cmd[-3] for cmd in commands], stages)
            self.assertEqual(commands[-1][-2:], ["off", "uefi"])

    def test_vm_failure(self):
        serial = runner.Serial(None)
        serial.data = b"LAB ERROR guest line 12\nLAB installed\n"
        with patch("sys.stdout", new_callable=io.StringIO), self.assertRaises(RuntimeError):
            serial.until("installed", 1)


if __name__ == "__main__":
    unittest.main()
