"""Tests for the low-memory installer profile (no package installation)."""
from __future__ import annotations

import importlib.util
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("jarvis_setup", ROOT / "setup.py")
SETUP = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(SETUP)


class LightweightInstallerTests(unittest.TestCase):
    def test_lightweight_profile_selects_its_own_manifest(self):
        self.assertEqual(
            SETUP.requirements_file("lightweight"),
            "requirements-lightweight.txt",
        )

    def test_standard_profile_remains_the_default(self):
        self.assertEqual(SETUP.build_parser().parse_args([]).profile, "standard")
        self.assertEqual(SETUP.requirements_file("standard"), "requirements.txt")

    def test_unknown_profile_is_rejected(self):
        with self.assertRaises(ValueError):
            SETUP.requirements_file("ultra")

    def test_lightweight_manifest_has_core_runtime_dependencies(self):
        manifest = (ROOT / "requirements-lightweight.txt").read_text(
            encoding="utf-8"
        ).lower()
        for package in ("pyqt6", "sounddevice", "numpy", "google-genai", "psutil"):
            with self.subTest(package=package):
                self.assertIn(package, manifest)

    def test_lightweight_manifest_omits_large_optional_integrations(self):
        manifest = (ROOT / "requirements-lightweight.txt").read_text(
            encoding="utf-8"
        ).lower()
        for package in (
            "playwright", "opencv-python", "mss", "faster-whisper",
            "piper-tts", "mediapipe", "google-api-python-client",
            "fastapi", "uvicorn",
        ):
            with self.subTest(package=package):
                self.assertNotIn(package, manifest)


if __name__ == "__main__":
    unittest.main()
