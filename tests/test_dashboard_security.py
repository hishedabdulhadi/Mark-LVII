"""Focused regression tests for the remote dashboard security boundary.

Run with:
    python -m unittest discover -s tests -p "test_dashboard*.py" -v

These tests use FastAPI's in-process test client. They do not start a listener,
need a microphone, or contact an AI provider.
"""
from __future__ import annotations

import json
import re
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

from dashboard import server as dashboard_server


class DashboardSecurityTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.dashboard = dashboard_server.DashboardServer()
        self.dashboard._uploads_dir = Path(self.temp.name)
        self.client = TestClient(self.dashboard.app)

    def tearDown(self):
        self.client.close()
        self.temp.cleanup()

    def _paired_device(self):
        key = self.dashboard.new_key()
        response = self.client.get("/auto-login", params={"key": key})
        self.assertEqual(response.status_code, 200)
        match = re.search(
            r"localStorage\.setItem\('jarvis_device_token','([^']+)'\)",
            response.text,
        )
        self.assertIsNotNone(match, "QR flow should issue a persistent device token")
        return match.group(1)

    def _login(self):
        key = self.dashboard.new_key()
        response = self.client.post("/login", json={"pin": key})
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json().get("ok"))
        return response.json()["token"]

    def test_device_token_reconnects_before_expiry(self):
        device = self._paired_device()
        response = self.client.post(
            "/api/device-login", json={"device_token": device}
        )
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json()["ok"])
        self.assertIn(response.json()["token"], self.dashboard._tokens)

    def test_expired_device_token_is_rejected_and_removed(self):
        device = self._paired_device()
        self.dashboard._device_sessions[device]["expires_at"] = 0
        response = self.client.post(
            "/api/device-login", json={"device_token": device}
        )
        self.assertEqual(response.status_code, 401)
        self.assertNotIn(device, self.dashboard._device_sessions)

    def test_unknown_device_token_is_rejected(self):
        response = self.client.post(
            "/api/device-login", json={"device_token": "not-a-real-token"}
        )
        self.assertEqual(response.status_code, 401)

    def test_expired_bearer_token_is_rejected_and_removed(self):
        token = "expired-session-token"
        self.dashboard._tokens[token] = (
            dashboard_server.time.time() - dashboard_server._TOKEN_TTL_SECONDS - 1
        )
        response = self.client.post(
            "/api/wake", headers={"Authorization": f"Bearer {token}"}
        )
        self.assertEqual(response.status_code, 401)
        self.assertNotIn(token, self.dashboard._tokens)

    def test_https_requires_setting_and_both_certificate_files(self):
        root = Path(self.temp.name)
        config_dir = root / "config"
        cert_dir = config_dir / "certs"
        cert_dir.mkdir(parents=True)
        config = config_dir / "api_keys.json"
        with patch.object(dashboard_server, "BASE_DIR", root):
            config.write_text(json.dumps({"dashboard_https": True}), encoding="utf-8")
            self.assertFalse(dashboard_server.DashboardServer._ssl_enabled())
            (cert_dir / "jarvis.key").write_text("key", encoding="utf-8")
            (cert_dir / "jarvis.crt").write_text("cert", encoding="utf-8")
            self.assertTrue(dashboard_server.DashboardServer._ssl_enabled())
            config.write_text(json.dumps({"dashboard_https": False}), encoding="utf-8")
            self.assertFalse(dashboard_server.DashboardServer._ssl_enabled())

    def test_individual_revoke_ends_that_devices_sessions(self):
        device = self._paired_device()
        reconnect = self.client.post(
            "/api/device-login", json={"device_token": device}
        )
        live_token = reconnect.json()["token"]
        admin_token = self._login()
        response = self.client.post(
            "/api/revoke-device",
            json={"device_token": device},
            headers={"Authorization": f"Bearer {admin_token}"},
        )
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json()["revoked"])
        self.assertNotIn(device, self.dashboard._device_sessions)
        self.assertNotIn(live_token, self.dashboard._tokens)

    def test_revoke_all_keeps_calling_session_and_ends_other_sessions(self):
        device = self._paired_device()
        reconnect = self.client.post(
            "/api/device-login", json={"device_token": device}
        )
        live_token = reconnect.json()["token"]
        admin_token = self._login()
        response = self.client.post(
            "/api/revoke-devices",
            headers={"Authorization": f"Bearer {admin_token}"},
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn(admin_token, self.dashboard._tokens)
        self.assertNotIn(live_token, self.dashboard._tokens)
        self.assertEqual(self.dashboard._device_sessions, {})

    def test_revoke_endpoints_require_authentication(self):
        one = self.client.post("/api/revoke-devices")
        two = self.client.post("/api/revoke-device", json={"device_token": "x"})
        self.assertEqual(one.status_code, 401)
        self.assertEqual(two.status_code, 401)

    def test_upload_same_filename_never_overwrites_existing_file(self):
        token = self._login()
        headers = {"Authorization": f"Bearer {token}"}
        first = self.client.post(
            "/api/upload", headers=headers,
            files={"file": ("notes.txt", b"first", "text/plain")},
        )
        second = self.client.post(
            "/api/upload", headers=headers,
            files={"file": ("notes.txt", b"second", "text/plain")},
        )
        self.assertEqual(first.status_code, 200)
        self.assertEqual(second.status_code, 200)
        self.assertNotEqual(first.json()["name"], second.json()["name"])
        self.assertEqual(
            (Path(self.temp.name) / first.json()["name"]).read_bytes(), b"first"
        )
        self.assertEqual(
            (Path(self.temp.name) / second.json()["name"]).read_bytes(), b"second"
        )

    def test_oversized_upload_is_removed_without_touching_existing_file(self):
        token = self._login()
        headers = {"Authorization": f"Bearer {token}"}
        existing = Path(self.temp.name) / "large.bin"
        existing.write_bytes(b"keep")
        with patch.object(dashboard_server, "MAX_UPLOAD_MB", 0):
            response = self.client.post(
                "/api/upload", headers=headers,
                files={"file": ("large.bin", b"x", "application/octet-stream")},
            )
        self.assertEqual(response.status_code, 413)
        self.assertEqual(existing.read_bytes(), b"keep")
        self.assertEqual(list(Path(self.temp.name).iterdir()), [existing])


if __name__ == "__main__":
    unittest.main()
