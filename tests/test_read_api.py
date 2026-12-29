# SPDX-License-Identifier: AGPL-3.0-or-later
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import threading
import time
import types
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]
REVISION = "c1ba52c1a3c45f475dd774cebdbb7408a33c6165"
SPEC_HASH = "6399d8eab96d6665403d08a930d62d24ba3a9d8c4cd61ff9519a37d4bdab6022"
CONTRACT_REPO = Path(os.environ.get("THREEDPPM_CONTRACT_REPO", ROOT.parent / ".review-3dppm"))
TOKEN = "synthetic-token-for-local-test-only"

spec = importlib.util.spec_from_file_location("snapshot", ROOT / "plugin/3dppm_snapshot.py")
plugin = importlib.util.module_from_spec(spec)
orca = types.SimpleNamespace(
    pages=types.SimpleNamespace(PagesPluginCapabilityBase=object), base=object, plugin=lambda cls: cls
)
with patch.dict(sys.modules, {"orca": orca}):
    spec.loader.exec_module(plugin)


def contract_bytes(path):
    return subprocess.check_output(["git", "-C", str(CONTRACT_REPO), "show", f"{REVISION}:docs/api/{path}"])


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *_):
        pass

    def do_GET(self):
        self.server.requests.append((self.path, self.headers.get("Authorization")))
        if self.server.delay:
            time.sleep(self.server.delay)
        status, body = self.server.routes.get(self.path, (404, b"{}"))
        with_body = body if isinstance(body, bytes) else json.dumps(body).encode()
        self.send_response(status)
        if status == 302:
            self.send_header("Location", "/credential-capture")
        self.send_header("Content-Length", str(len(with_body)))
        self.end_headers()
        try:
            self.wfile.write(with_body)
        except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError):
            pass


class ReadApiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        manifest = json.loads(contract_bytes("contract-manifest.json"))
        assert manifest["sha256"] == SPEC_HASH
        assert hashlib.sha256(contract_bytes("openapi-v1.yaml")).hexdigest() == SPEC_HASH
        cls.examples = {}
        for name, digest in manifest["example_sha256"].items():
            contents = contract_bytes(f"examples/{name}")
            assert hashlib.sha256(contents).hexdigest() == digest, name
            cls.examples[name] = json.loads(contents)

    def setUp(self):
        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.server.requests = []
        self.server.routes = {}
        self.server.delay = 0
        worker = threading.Thread(target=self.server.serve_forever, kwargs={"poll_interval": 0.02})
        worker.start()
        self.addCleanup(worker.join)
        self.addCleanup(self.server.server_close)
        self.addCleanup(self.server.shutdown)
        self.client = plugin.ReadApi(f"http://127.0.0.1:{self.server.server_port}", TOKEN, timeout=0.25)

    def route(self, path, status, value):
        self.server.routes["/api/v1" + path] = (status, value)

    def test_contract_success_and_pagination(self):
        self.route("/health", 200, self.examples["health.json"])
        self.route("/profiles?limit=25&offset=0", 200, self.examples["profiles-first-page.json"])
        self.route("/profiles?limit=25&offset=1", 200, self.examples["profiles-second-page.json"])
        self.route("/profiles/PRF-DEMO-A/attempts?limit=25&offset=0", 200, self.examples["attempts.json"])
        self.route("/attempts/ATT-DEMO-B/parameters?limit=25&offset=0", 200, self.examples["parameters.json"])
        self.assertEqual(self.client.health(), "1.0.0")
        first = self.client.listing("profiles")
        second = self.client.listing("profiles", offset=first["page"]["next_offset"])
        self.assertIsNone(second["page"]["next_offset"])
        attempts = self.client.listing("attempts", first["items"][0]["id"])
        self.assertEqual(attempts["best_attempt_id"], "ATT-DEMO-B")
        self.assertEqual(self.client.listing("parameters", attempts["best_attempt_id"])["items"][0]["value_text"], "0.20")
        self.assertIsNone(self.server.requests[0][1])
        self.assertTrue(all(header == "Bearer " + TOKEN for _, header in self.server.requests[1:]))

    def test_errors_and_redirect_no_secret_disclosure(self):
        for status in (401, 403, 404, 500, 503, 302):
            with self.subTest(status=status):
                self.route("/profiles?limit=25&offset=0", status, {"detail": TOKEN})
                with self.assertRaisesRegex(plugin.ApiError, str(status)) as failure:
                    self.client.listing("profiles")
                self.assertNotIn(TOKEN, str(failure.exception))
        self.assertTrue(all(path.startswith("/api/v1/profiles?") for path, _ in self.server.requests))

    def test_timeout_and_bad_data(self):
        self.server.delay = 0.4
        with self.assertRaisesRegex(plugin.ApiError, "Zeitlimit"):
            self.client.health()
        self.server.delay = 0
        for payload in (b"{", {}, {"status": "ok", "api_major": 2, "contract_version": "2.0.0"}):
            self.route("/health", 200, payload)
            with self.assertRaises(plugin.ApiError):
                self.client.health()
        self.route("/profiles?limit=25&offset=0", 200, {"items": [{"id": []}], "page": {}})
        with self.assertRaises(plugin.ApiError):
            self.client.listing("profiles")

    def test_denied_orca_network_permission(self):
        error = plugin.urllib.error.URLError(PermissionError("synthetic blocked target"))
        with patch.object(self.client._opener, "open", side_effect=error):
            with self.assertRaisesRegex(plugin.ApiError, "OrcaSlicer-Netzwerkfreigabe") as failure:
                self.client.health()
        self.assertNotIn("synthetic blocked target", str(failure.exception))

    def test_encoded_opaque_id_and_address_validation(self):
        self.route("/profiles/a%20%3F%23/attempts?limit=25&offset=0", 200,
                   dict(self.examples["attempts-empty.json"], profile_id="a ?#"))
        self.assertEqual(self.client.listing("attempts", "a ?#")["items"], [])
        for base in ("http://example.test", "https://user:pass@example.test", "https://example.test/?x=1"):
            with self.assertRaises(plugin.ApiError):
                plugin.ReadApi(base)


if __name__ == "__main__":
    unittest.main()
