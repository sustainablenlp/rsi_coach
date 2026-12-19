"""Regression coverage for API entry points and secret-free smoke diagnostics."""

import contextlib
import importlib.util
import io
import json
import os
from pathlib import Path
import subprocess
import tempfile
import threading
import unittest
from http.client import HTTPConnection
from http.server import ThreadingHTTPServer
from unittest.mock import patch

import app
from auth import release, server


ROOT = Path(__file__).resolve().parents[1]
PROBE_TOKEN = "synthetic-probe-token-" * 2
OTHER_SECRET = "synthetic-private-query-or-body"
REF = "abcdefghijklmnopqrst"


def load_handler(relative_path):
    spec = importlib.util.spec_from_file_location("vercel_entrypoint", ROOT / relative_path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.handler


class VercelHandlerTests(unittest.TestCase):
    def test_all_supported_route_depths_share_the_handler(self):
        for path in ("api/[path].py", "api/[path]/[item].py", "api/[path]/[item]/[action].py"):
            with self.subTest(path=path):
                self.assertTrue(issubclass(load_handler(path), app.RequestHandler))

    def test_nested_release_post_retains_auth_and_logs_only_safe_fields(self):
        handler = load_handler("api/[path]/[item].py")
        logs = io.StringIO()
        with (
            patch.dict(os.environ, {release.PROBE_TOKEN_ENV: PROBE_TOKEN}, clear=True),
            patch.object(app, "check_release_target", return_value=({"ok": True}, 200)) as check,
            contextlib.redirect_stderr(logs),
            self.assertLogs("app", "WARNING") as entry,
            self.assertLogs("auth.release", "WARNING") as rejected,
            ThreadingHTTPServer(("127.0.0.1", 0), handler) as httpd,
        ):
            thread = threading.Thread(target=httpd.serve_forever)
            thread.start()
            try:
                for token, expected in (("", 404), (OTHER_SECRET, 404), (PROBE_TOKEN, 200)):
                    connection = HTTPConnection("127.0.0.1", httpd.server_port, timeout=5)
                    headers = {"Authorization": "Bearer " + token} if token else {}
                    connection.request(
                        "POST", "/api/release/check?private=" + OTHER_SECRET,
                        body=json.dumps({"project_ref": REF, "check_database": False}),
                        headers=headers,
                    )
                    response = connection.getresponse()
                    self.assertEqual(response.status, expected)
                    self.assertEqual(json.loads(response.read()), {"ok": True} if expected == 200 else {"error": "Not found"})
                    connection.close()
                check.assert_called_once_with({"project_ref": REF, "check_database": False})
            finally:
                httpd.shutdown()
                thread.join()
        self.assertIn("POST received: route=/api/release/check authorization_present=False", "\n".join(entry.output))
        self.assertIn("POST received: route=/api/release/check authorization_present=True", "\n".join(entry.output))
        output = logs.getvalue() + "\n".join(entry.output + rejected.output)
        self.assertIn("POST /api/release/check status=404", output)
        self.assertIn("POST /api/release/check status=200", output)
        for secret in (PROBE_TOKEN, OTHER_SECRET, REF):
            self.assertNotIn(secret, output)

    def test_post_to_normal_application_route_still_requires_session(self):
        with (
            patch.dict(os.environ, {"RSI_COACH_ENV": "development"}, clear=True),
            patch.object(server, "AUTH_CONFIGURED", True),
            patch.object(app.recruiting, "create_conversation") as create,
            self.assertLogs("app", "WARNING"),
            contextlib.redirect_stderr(io.StringIO()),
            ThreadingHTTPServer(("127.0.0.1", 0), load_handler("api/[path]/[item]/[action].py")) as httpd,
        ):
            thread = threading.Thread(target=httpd.serve_forever)
            thread.start()
            try:
                connection = HTTPConnection("127.0.0.1", httpd.server_port, timeout=5)
                connection.request("POST", "/api/recruiting/1/conversations", body=b"{}")
                response = connection.getresponse()
                self.assertEqual(response.status, 401)
                response.read()
                connection.close()
                create.assert_not_called()
            finally:
                httpd.shutdown()
                thread.join()


# Simulate the pinned CLI's curl output contract without contacting a deployment.
FAKE_VERCEL = r'''#!/usr/bin/env python3
import json
import os
from pathlib import Path
import sys

args = sys.argv[1:]
path = args[1]
assert args[0] == "curl"
assert args[args.index("--deployment") + 1] == "https://staged.example.test"
assert args[args.index("--token") + 1] == os.environ["VERCEL_TOKEN"]
assert "--" in args
assert args[args.index("--write-out") + 1] == "%{http_code}"
secret = os.environ["OTHER_SECRET"]
print(secret, file=sys.stderr)
method = args[args.index("--request") + 1]
status = "200"
if path == "/":
    assert method == "GET"
    body = '<script src="/frontend/app.js"></script>'
elif path == "/api/config":
    assert method == "GET"
    body = json.dumps({"supabase_url": os.environ["EXPECTED_SUPABASE_URL"], "allow_password": False, "supabase_publishable_key": secret})
else:
    assert path == "/api/release/check" and method == "POST"
    assert "Authorization: Bearer " + os.environ["RSI_COACH_RELEASE_PROBE_TOKEN"] in args
    assert json.loads(args[args.index("--data") + 1]) == {"project_ref": os.environ["SUPABASE_PROJECT_REF"], "check_database": os.environ["CHECK_MODE"] == "ready"}
    mode = os.environ["MOCK_RESPONSE"]
    if mode == "ok":
        body = '{"ok":true}'
    elif mode == "known":
        status, body = "503", '{"error":"Release database check failed"}'
    elif mode == "unknown":
        status, body = "404", json.dumps({"error": secret})
    elif mode == "html":
        status, body = "404", "<html>" + secret + "</html>"
    elif mode == "invalid":
        body = secret
    elif mode == "redirect":
        status, body = "302", secret
    else:
        print(secret)
        sys.exit(7)
Path(args[args.index("--output") + 1]).write_text(body)
print(status, end="")
'''


class SmokeScriptTests(unittest.TestCase):
    def run_smoke(self, response, mode="preflight"):
        with tempfile.TemporaryDirectory() as directory:
            cli = Path(directory) / "vercel"
            cli.write_text(FAKE_VERCEL)
            cli.chmod(0o700)
            environment = {
                **os.environ,
                "PATH": directory + os.pathsep + os.environ["PATH"],
                "VERCEL_TOKEN": "synthetic-vercel-token",
                "RSI_COACH_RELEASE_PROBE_TOKEN": PROBE_TOKEN,
                "SUPABASE_PROJECT_REF": REF,
                "EXPECTED_SUPABASE_URL": "https://auth.example.test",
                "OTHER_SECRET": OTHER_SECRET,
                "CHECK_MODE": mode,
                "MOCK_RESPONSE": response,
                "TMPDIR": directory,
            }
            result = subprocess.run(
                ["sh", str(ROOT / "scripts/smoke-vercel.sh"), "https://staged.example.test", mode],
                env=environment, capture_output=True, text=True, timeout=15,
            )
            self.assertEqual(list(Path(directory).iterdir()), [cli])
        output = result.stdout + result.stderr
        for secret in (environment["VERCEL_TOKEN"], PROBE_TOKEN, OTHER_SECRET, REF):
            self.assertNotIn(secret, output)
        return result.returncode, output

    def test_success_in_both_release_modes(self):
        for mode in ("preflight", "ready"):
            code, output = self.run_smoke("ok", mode)
            self.assertEqual(code, 0, output)
            self.assertIn("POST /api/release/check HTTP 200 (CLI exit 0)", output)

    def test_status_and_allowlisted_error_are_reported_without_raw_body(self):
        for mocked, expected in (
            ("known", "release database check failed"),
            ("unknown", "unrecognized JSON response"),
            ("html", "unrecognized or non-JSON response"),
            ("invalid", "expected JSON release probe response"),
            ("redirect", "HTTP 302"),
            ("transport", "HTTP unavailable (CLI exit 7)"),
        ):
            with self.subTest(mocked=mocked):
                code, output = self.run_smoke(mocked)
                self.assertNotEqual(code, 0)
                self.assertIn(expected, output)
                self.assertIn("POST /api/release/check", output)
