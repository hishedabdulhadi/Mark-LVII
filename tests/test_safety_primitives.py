"""Regression tests for reversible actions and file path boundaries."""
from __future__ import annotations

import tempfile
import threading
import time
import unittest
from pathlib import Path
from unittest.mock import patch

from actions import file_controller
from core import confirm, undo
from memory import config_manager


class FilePathSafetyTests(unittest.TestCase):
    def test_path_inside_allowed_root_is_accepted(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            with patch.object(file_controller, "_SAFE_ROOTS", [root]):
                self.assertTrue(file_controller._is_safe_path(root / "notes.txt"))

    def test_path_outside_allowed_root_is_rejected(self):
        with tempfile.TemporaryDirectory() as allowed, tempfile.TemporaryDirectory() as other:
            with patch.object(file_controller, "_SAFE_ROOTS", [Path(allowed)]):
                self.assertFalse(file_controller._is_safe_path(Path(other) / "secret.txt"))

    def test_symlink_cannot_escape_allowed_root(self):
        with tempfile.TemporaryDirectory() as allowed, tempfile.TemporaryDirectory() as other:
            root, outside = Path(allowed), Path(other)
            link = root / "escape"
            try:
                link.symlink_to(outside, target_is_directory=True)
            except OSError as exc:
                self.skipTest(f"symlink creation unavailable: {exc}")
            with patch.object(file_controller, "_SAFE_ROOTS", [root]):
                self.assertFalse(file_controller._is_safe_path(link / "secret.txt"))


class IdentityDefaultsTests(unittest.TestCase):
    def test_default_assistant_name_is_mark_liv(self):
        with patch.object(config_manager, "load_api_keys", return_value={}):
            self.assertEqual(config_manager.get_assistant_name(), "MARK LIV")


class UndoTests(unittest.TestCase):
    def setUp(self):
        undo.clear()

    def tearDown(self):
        undo.clear()

    def test_undo_runs_latest_reversal(self):
        values = []
        undo.push_undo("first", lambda: values.append("first") or "restored first")
        undo.push_undo("second", lambda: values.append("second") or "restored second")
        self.assertEqual(undo.peek(), "second")
        self.assertIn("Undone: second", undo.undo_last())
        self.assertEqual(values, ["second"])
        self.assertEqual(undo.peek(), "first")

    def test_undo_stack_is_bounded(self):
        for i in range(undo.MAX_DEPTH + 2):
            undo.push_undo(str(i), lambda: "ok")
        self.assertEqual(len(undo.history()), undo.MAX_DEPTH)
        self.assertEqual(undo.peek(), str(undo.MAX_DEPTH + 1))


class ConfirmationGateTests(unittest.TestCase):
    def setUp(self):
        confirm.resolve(False)
        self.ran = threading.Event()
        confirm.bind(lambda *_: None, lambda: None)

    def tearDown(self):
        confirm.resolve(False)
        confirm.bind(None, None)

    def test_action_does_not_run_until_explicit_accept(self):
        result = confirm.request("test", "Test action", "Details", lambda: self.ran.set() or "done")
        self.assertIn("CONFIRMATION_PENDING", result)
        self.assertFalse(self.ran.is_set())
        confirm.resolve(True)
        self.assertTrue(self.ran.wait(2), "confirmed action should run on worker")

    def test_cancel_does_not_run_action(self):
        confirm.request("test", "Test action", "Details", lambda: self.ran.set() or "done")
        confirm.resolve(False)
        time.sleep(0.05)
        self.assertFalse(self.ran.is_set())

    def test_confirmation_expires(self):
        confirm.request("test", "Test action", "Details", lambda: self.ran.set() or "done")
        with confirm._lock:
            confirm._pending.at = time.monotonic() - confirm.TIMEOUT_SECONDS - 1
        confirm.resolve(True)
        time.sleep(0.05)
        self.assertFalse(self.ran.is_set())


if __name__ == "__main__":
    unittest.main()
