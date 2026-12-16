"""Check that production sessions are restricted to the enrolled owner."""

import json
import unittest
from io import BytesIO
from unittest.mock import patch

from auth import server


OWNER_ID = "10000000-0000-4000-8000-000000000001"
OTHER_ID = "20000000-0000-4000-8000-000000000002"


class FakeHandler:
    path = "/api/materials"
    headers = {"Authorization": "Bearer test-token"}

    def send_json(self, payload, status=200):
        self.response = status, payload

    @server.authenticated_api_request
    def do_GET(self):
        self.send_json({"ok": True})


class ProductionAuthTests(unittest.TestCase):
    def test_missing_owner_fails_closed(self):
        with patch.dict("os.environ", {}, clear=True), patch.object(server, "AUTH_CONFIGURED", True):
            self.assertIsNone(server.public_auth_config())
            handler = FakeHandler()
            handler.do_GET()
            self.assertEqual(handler.response[0], 503)

    def test_production_allows_only_owner_and_offers_only_google_and_github(self):
        environment = {"RSI_COACH_OWNER_USER_ID": OWNER_ID, "SUPABASE_OAUTH_PROVIDERS": "facebook"}
        with patch.dict("os.environ", environment, clear=True), patch.multiple(
            server, AUTH_CONFIGURED=True, SUPABASE_URL="https://auth.example.test", SUPABASE_PUBLISHABLE_KEY="public-key"
        ):
            config = server.public_auth_config()
            self.assertFalse(config["allow_password"])
            self.assertEqual(config["oauth_providers"], ["github", "google"])
            self.assertNotIn(OWNER_ID, config.values())
            for user_id, expected_status in ((OWNER_ID, 200), (OTHER_ID, 403)):
                with self.subTest(user_id=user_id), patch.object(server, "urlopen", return_value=BytesIO(json.dumps({"id": user_id}).encode())):
                    handler = FakeHandler()
                    handler.do_GET()
                    self.assertEqual(handler.response[0], expected_status)
