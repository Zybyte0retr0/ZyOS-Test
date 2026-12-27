"""Regressões sem exigir /dev/kvm nem privilégios no host de testes."""
import os
import unittest
from unittest.mock import call, patch

import accelerator


class AcceleratorTest(unittest.TestCase):
    def setUp(self):
        def mock(target, **kwargs):
            p = patch("accelerator." + target, **kwargs)
            self.addCleanup(p.stop)
            return p.start()

        env = patch.dict(os.environ, GITHUB_ACTIONS="false")
        self.addCleanup(env.stop)
        env.start()
        mock("_log")
        self.diagnose = mock("_diagnose")
        mock("diagnose_process")
        self.run_command = mock("_run", return_value='{"return":{"enabled":true}}')
        self.open_device = mock("os.open", return_value=50)
        self.close = mock("os.close")
        self.access = mock("os.access", return_value=False)
        self.ioctl = mock("fcntl.ioctl", side_effect=[12, 51, 12, 51])

    def test_lost_acl_between_boots_is_repaired_for_runner_only(self):
        os.environ["GITHUB_ACTIONS"] = "true"
        self.open_device.side_effect = [50, 50, PermissionError("negado"), 50, 50]
        for _ in range(2):
            self.assertEqual(accelerator.select_accelerator(require_kvm=True), "kvm")
        self.assertEqual(self.close.call_args_list, [call(51), call(50), call(50)] * 2)
        commands = [c.args[0] for c in self.run_command.call_args_list]
        self.assertEqual([c[0] for c in commands],
                         ["id", "qemu-system-x86_64", "id", "sudo", "qemu-system-x86_64"])
        self.assertEqual(commands[3], ["sudo", "-n", "setfacl", "-m",
                                       f"u:{os.geteuid()}:rw", "/dev/kvm"])

    def test_second_boot_fails_if_access_disappears_after_probe(self):
        self.open_device.side_effect = [50, 50, 50, PermissionError("negado")]
        self.assertEqual(accelerator.select_accelerator(), "kvm")
        with self.assertRaisesRegex(RuntimeError, "BLOQUEADO.*negado"):
            accelerator.select_accelerator(require_kvm=True)
        self.assertFalse(any(c.args[0][0] == "sudo" for c in self.run_command.call_args_list))

    def test_missing_device(self):
        self.open_device.side_effect = FileNotFoundError("/dev/kvm")
        self.assertEqual(accelerator.select_accelerator(), "tcg")
        with self.assertRaisesRegex(RuntimeError, "BLOQUEADO.*/dev/kvm"):
            accelerator.select_accelerator(require_kvm=True)

    def test_create_vm_rejected(self):
        self.ioctl.side_effect = [12, PermissionError("CREATE_VM negado")]
        self.assertEqual(accelerator.select_accelerator(), "tcg")
        self.close.assert_called_once_with(50)

    def test_qemu_denied_after_ioctl_retains_both_diagnostics(self):
        self.run_command.side_effect = ["runner", RuntimeError("qemu: Permission denied")]
        with self.assertRaisesRegex(RuntimeError, "BLOQUEADO.*Permission denied"):
            accelerator.select_accelerator(require_kvm=True)
        self.assertEqual(self.diagnose.call_args_list, [
            call("antes-open"), call("após-ioctl"), call("após-qemu")])
        self.assertEqual(self.close.call_args_list, [call(51), call(50)])

    def test_qemu_does_not_confirm_kvm(self):
        self.run_command.return_value = '{"return":{"enabled":false}}'
        with self.assertRaisesRegex(RuntimeError, "query-kvm"):
            accelerator.select_accelerator(require_kvm=True)

    def test_device_policy_denied_despite_acl(self):
        os.environ["GITHUB_ACTIONS"] = "true"
        self.open_device.side_effect = PermissionError("negado")
        self.access.return_value = True
        self.assertEqual(accelerator.select_accelerator(), "tcg")
        self.run_command.assert_called_once_with(["id"])


if __name__ == "__main__":
    unittest.main()
