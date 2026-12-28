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
                live = runner.command(self.work, firmware, True, "kvm")
                disk = runner.command(self.work, firmware, False, "kvm")
                self.assertEqual(copy.call_count, int(firmware == "uefi"))
            for option in ("-kernel", "-initrd", "-cdrom", "-append", "-no-reboot"):
                self.assertIn(option, live)
                self.assertNotIn(option, disk)
            self.assertNotIn(".iso", " ".join(disk))
            self.assertIn("kvm", disk)
            self.assertEqual("VARS.fd" in " ".join(disk), firmware == "uefi")
            self.assertIn("virtio-blk-pci,drive=lab,serial=ZYOSLAB", disk)

    def test_reprobe_after_live_exit(self):
        dest = self.out / "install-bios"
        dest.mkdir()
        lab = self.work / "ram/lab"
        lab.mkdir(parents=True)
        (lab / "password").write_bytes(b"test")
        def collect(*_):
            for page in runner.PAGES:
                (dest / (page + ".png")).touch()
        with patch.object(runner, "select_accelerator", side_effect=["kvm", "tcg"]) as probe, \
             patch.object(runner, "collect_images", side_effect=collect), \
             patch.object(runner.Serial, "until", return_value={
                 "driver", "erase-new-qcow2", "summary-ok", "finished", "installed"}), \
             patch.object(runner, "installed", return_value=False), patch("subprocess.Popen") as spawn:
            vm = spawn.return_value.__enter__.return_value
            vm.wait.return_value = vm.poll.return_value = 0
            with patch("sys.stdout", new_callable=io.StringIO):
                runner.main("bios", self.work)
            self.assertEqual(probe.call_count, 2)
            for call, accel, cpu in zip(spawn.call_args_list, ("kvm", "tcg"), ("host", "max"), strict=True):
                args = call.args[0]
                self.assertEqual(args[args.index("-accel")+1], accel)
                self.assertEqual(args[args.index("-cpu")+1], cpu)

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

    def test_video_samples(self):
        for pixel, expected in [(b"\xff\0\0", 255), (b"\0\0\xff", -255)]:
            self.assertEqual(runner.dominant(b"P6\n2 1\n255\n" + pixel * 2), expected)
        with self.assertRaises(ValueError):
            runner.dominant(b"P6\n2 2\n255\n")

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

    def test_motion_requires_all_cycles_and_rejection(self):
        base = {"scene-rejected", "services-ok", "auth-accepted", "wayland-created",
                "session-responsive", "screen-unlocked"}
        base.update(f"scene-pass {i} plasmaKiB=100" for i in range(1, 31))
        for missing in ("scene-rejected", "scene-pass 30 plasmaKiB=100", "services-ok", None):
            tty = Mock()
            tty.until.return_value = base - {missing}
            if missing:
                with self.assertRaisesRegex(RuntimeError, "cinematográfico"):
                    runner.motion_stress(tty, b"", Mock())
            else:
                runner.motion_stress(tty, b"", Mock())

    def test_recovery_requires_all_lock_and_unlock_markers(self):
        required = runner.GRAPHICAL_STAGES | {"show-widgets", "desktop-loop", "desktop-resized", "recovery-automatic",
            "motion-locked", "motion-unlocked", "corrupt-locked", "corrupt-unlocked",
            "absent-locked", "absent-unlocked", "recovery-corrupt", "recovery-absent",
            "recovery-clean", "services-ok"}
        tty = Mock()
        for missing in required:
            tty.until.return_value = required - {missing}
            with self.assertRaises(RuntimeError):
                runner.recovery_test(tty, b"", Mock())
        tty.until.return_value = required
        runner.recovery_test(tty, b"", Mock())

    def test_paired_sessions(self):
        for broken in (None, "duplicate", "missing"):
            tty = Mock()
            reports = [runner.GRAPHICAL_STAGES | {"boot-id " + str(i), "services-ok"} for i in range(4)]
            if broken == "duplicate":
                reports[1] = reports[0]
            elif broken == "missing":
                reports[-1].remove("screen-unlocked")
            tty.until.side_effect = reports
            with patch("sys.stdout", new_callable=io.StringIO):
                if broken:
                    with self.assertRaisesRegex(RuntimeError, "pareada"):
                        runner.sessions(tty, b"", Mock(), "5")
                else:
                    runner.sessions(tty, b"", Mock(), "6")
                    self.assertEqual(tty.login.call_count, 4)
                    self.assertTrue(tty.send.call_args.args[0].endswith(b"session off bios"))

    def test_reboot_plan(self):
        for alternate in (False, True):
            tty = Mock()
            stages = ["first", "update"] + (["alternate", "original"] if alternate else [])
            stages += ["default", "widgets"] + ["cycle"] * 19
            reports = [{"boot-id " + str(i)} for i in range(len(stages))]
            if not alternate:
                reports[1].add("no-alternate-available")
            for report in reports[stages.index("default"):]:
                report.update(runner.GRAPHICAL_STAGES)
            reports[stages.index("default")].update({"window-ok " + name for name in
                                                      ("zynsole", "zyscript", "zyrchives", "chromium")})
            reports[stages.index("widgets")].add("widget-persisted-removed")
            reports[stages.index("default")].update(("motion-prepared", "motion-locked", "motion-unlocked", "motion-restored"))
            tty.until.side_effect = reports
            with patch("sys.stdout", new_callable=io.StringIO):
                runner.installed(tty, b"", "uefi", 20, Mock())
            commands = [args[0][0].decode().split() for args in tty.send.call_args_list]
            self.assertEqual([cmd[-3] for cmd in commands], stages)
            self.assertEqual(commands[-1][-2:], ["off", "uefi"])

    def test_installed_window_response_required(self):
        tty = Mock()
        tty.until.side_effect = [{"boot-id a"}, {"boot-id b", "no-alternate-available"},
                                 runner.GRAPHICAL_STAGES | {"boot-id c", "window-ok zynsole",
                                                            "window-ok zyscript", "window-ok zyrchives"}]
        with patch("sys.stdout", new_callable=io.StringIO), self.assertRaisesRegex(RuntimeError, "chromium"):
            runner.installed(tty, b"", "bios", 0, Mock())

    def test_short_run_needs_widget_reboot(self):
        tty = Mock()
        tty.until.side_effect = [{"boot-id a"}, {"boot-id b", "no-alternate-available"},
            runner.GRAPHICAL_STAGES | {"boot-id c", "motion-prepared", "motion-locked",
                                       "motion-unlocked", "motion-restored", "window-ok zynsole",
                                       "window-ok zyscript", "window-ok zyrchives", "window-ok chromium"},
            runner.GRAPHICAL_STAGES | {"boot-id d"}]
        with patch("sys.stdout", new_callable=io.StringIO), self.assertRaisesRegex(
                RuntimeError, "Persistência de widget"):
            runner.installed(tty, b"", "bios", 0, Mock())

    def test_focus_requires_reversible_probe(self):
        blank = b"P6\n640 480\n255\n" + bytes(640 * 480 * 3)
        placeholder = bytearray(blank)
        for y in range(300, 309):
            start = len(b"P6\n640 480\n255\n") + (y*640+210)*3
            placeholder[start:start+36] = b"\x99"*36
        request = Mock()
        with patch("time.sleep"), patch("sys.stdout", new_callable=io.StringIO):
            runner.focus_greeter(request, Mock(side_effect=[placeholder, blank, placeholder]), 1)
            with self.assertRaisesRegex(RuntimeError, "foco"):
                runner.focus_greeter(request, Mock(return_value=placeholder), 0)
            with self.assertRaisesRegex(RuntimeError, "foco"):
                runner.focus_greeter(request, Mock(side_effect=[placeholder, blank, blank]), 0)

    def test_chord_releases_modifiers_last(self):
        request = Mock()
        runner.send_chord(request, ["shift", "a"])
        events = request.call_args.kwargs["events"]
        self.assertEqual([(e["data"]["key"]["data"], e["data"]["down"]) for e in events],
                         [("shift", True), ("a", True), ("a", False), ("shift", False)])

    def test_vm_failure(self):
        serial = runner.Serial(None)
        serial.data = b"LAB ERROR guest line 12\nLAB installed\n"
        with patch("sys.stdout", new_callable=io.StringIO), self.assertRaises(RuntimeError):
            serial.until("installed", 1)


if __name__ == "__main__":
    unittest.main()
