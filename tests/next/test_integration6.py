"""Offline Calamares/GRUB contract tests. Never run dpkg or access a real disk."""
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[2]
SPEC = spec_from_file_location("install_grub", ROOT / "linux/calamares/install-grub.py")
grub = module_from_spec(SPEC)
SPEC.loader.exec_module(grub)

# Arguments assembled by Calamares 3.3.14 bootloader/main.py.
BIOS = ["--target=i386-pc", "--recheck", "--force", "/dev/vda"]
UEFI = ["--target=x86_64-efi", "--efi-directory=/boot/efi", "--bootloader-id=ZyOS", "--force"]


class Bootloader(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.esp = self.root / "boot/efi"
        self.vendor = self.esp / "EFI/ZyOS"
        self.fallback = self.esp / "EFI/BOOT/BOOTX64.EFI"
        self.commands = self.enterContext(patch.object(grub, "subprocess", autospec=True))
        self.enterContext(patch.object(grub, "ESP", self.esp))

    def test_reject_wrong_target(self):
        for args, efi in ((UEFI, False), (BIOS, True), (UEFI + ["--removable"], True),
                          (BIOS + ["/dev/vdb"], False)):
            with self.subTest(args=args), self.assertRaises(ValueError):
                grub.plan(args, efi)
        self.assertFalse(self.commands.mock_calls)

    def test_reject_live_root(self):
        with patch.object(grub.os, "geteuid", return_value=0), \
             patch.object(grub.os.path, "samefile", return_value=True), \
             self.assertRaises(RuntimeError):
            grub.main(UEFI)
        self.assertFalse(self.commands.mock_calls)

    def test_bios_stable_identifier_and_unique_parent(self):
        disk = self.root / "vda"
        disk.touch()
        by_id = self.root / "by-id"
        by_id.mkdir()
        (by_id / "virtio-ZYOSLAB").symlink_to(disk)
        paths = {"/dev/vda": disk, "/dev/disk/by-id": by_id}
        with patch.object(grub, "Path", side_effect=paths.__getitem__), \
             patch.object(Path, "is_block_device", return_value=True):
            for disks in ([disk], [self.root / "vdb"], [disk, self.root / "vdb"]):
                parents = "\n".join(f"{item} disk" for item in disks)
                self.commands.check_output.side_effect = ["/dev/vda1", parents]
                if disks == [disk]:
                    package, answers = grub.plan(BIOS, False)
                    self.assertEqual(package, "grub-pc")
                    self.assertEqual(answers, f"grub-pc grub-pc/install_devices multiselect {by_id}/virtio-ZYOSLAB\n")
                else:
                    with self.assertRaises(ValueError):
                        grub.plan(BIOS, False)

    def test_efi_requires_fat_and_unused_vendor_path(self):
        self.commands.check_output.return_value = "ext4"
        with self.assertRaises(ValueError):
            grub.plan(UEFI, True)
        self.commands.check_output.return_value = "vfat"
        package, answers = grub.plan(UEFI, True)
        self.assertEqual(package, "grub-efi-amd64")
        self.assertIn("grub2/update_nvram boolean false", answers)
        self.assertIn("grub2/force_efi_extra_removable boolean false", answers)
        self.vendor.mkdir(parents=True)
        with self.assertRaises(ValueError):
            grub.plan(UEFI, True)

    def test_fallback_preserves_another_bootloader(self):
        self.vendor.mkdir(parents=True)
        (self.vendor / "grubx64.efi").write_bytes(b"ZyOS")
        grub.fallback(self.esp)
        self.assertEqual(self.fallback.read_bytes(), b"ZyOS")
        self.fallback.write_bytes(b"other system")
        grub.fallback(self.esp)
        self.assertEqual(self.fallback.read_bytes(), b"other system")

    def test_incomplete_offline_package_aborts(self):
        self.commands.check_output.return_value = "unpacked"
        with self.assertRaises(RuntimeError):
            grub.configure("grub-pc", "")
        self.commands.run.assert_called_once()
        call = self.commands.run.call_args
        self.assertEqual(call.args[0], ["dpkg", "-i", grub.OFFLINE / "grub-pc.deb"])
        self.assertTrue(call.kwargs["check"])
        self.assertEqual(call.kwargs["env"]["DEBIAN_FRONTEND"], "noninteractive")


if __name__ == "__main__":
    unittest.main()
