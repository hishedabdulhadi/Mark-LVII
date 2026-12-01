"""Tests for the dependency-free JARVIS preflight diagnostics."""
from __future__ import annotations

import importlib.util
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "jarvis_diagnostics", ROOT / "scripts" / "jarvis_diagnostics.py"
)
DIAGNOSTICS = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(DIAGNOSTICS)


class DiagnosticsTests(unittest.TestCase):
    def test_report_has_expected_sections(self):
        with tempfile.TemporaryDirectory() as folder:
            report = DIAGNOSTICS.collect_diagnostics(Path(folder))
        self.assertIn("core_dependencies", report)
        self.assertIn("optional_dependencies", report)
        self.assertIn("recommendations", report)

    def test_api_key_value_is_never_returned(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            config = root / "config"
            config.mkdir()
            secret = "THIS-MUST-NEVER-APPEAR"
            (config / "api_keys.json").write_text(
                json.dumps({"gemini_api_key": secret}), encoding="utf-8"
            )
            report = DIAGNOSTICS.collect_diagnostics(root)
        self.assertTrue(report["gemini_key_configured"])
        self.assertNotIn(secret, repr(report))

    def test_invalid_config_is_reported_without_crashing(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            config = root / "config"
            config.mkdir()
            (config / "api_keys.json").write_text("{broken", encoding="utf-8")
            report = DIAGNOSTICS.collect_diagnostics(root)
        self.assertTrue(report["gemini_config_file_present"])
        self.assertFalse(report["gemini_key_configured"])

    def test_missing_psutil_does_not_break_report(self):
        with tempfile.TemporaryDirectory() as folder:
            with patch.dict("sys.modules", {"psutil": None}):
                report = DIAGNOSTICS.collect_diagnostics(Path(folder))
        self.assertIn("ram_gb", report)


if __name__ == "__main__":
    unittest.main()
