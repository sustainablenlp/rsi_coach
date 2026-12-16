"""Unit tests for study-material validation and API authentication."""

import unittest
from io import BytesIO
from unittest.mock import patch
from urllib.error import HTTPError

import app
import auth.server
from auth.providers import configured_oauth_providers
import recruiting
import study


class StudyMaterialValidationTests(unittest.TestCase):
    def test_material_requires_title_url_and_category(self):
        with self.assertRaisesRegex(ValueError, "Title, URL, and category"):
            study.validate_material({"title": "Only a title"})

    def test_confidence_is_limited_to_supported_buckets(self):
        material = {
            "title": "Attention Is All You Need",
            "url": "https://arxiv.org/abs/1706.03762",
            "category": "Transformer",
            "confidence": "Low",
        }
        self.assertEqual(study.validate_material(material)["confidence"], "Low")
        material["confidence"] = "Uncertain"
        with self.assertRaisesRegex(ValueError, "Confidence must be"):
            study.validate_material(material)


class AuthenticationTests(unittest.TestCase):
    def setUp(self):
        environment = patch.dict("os.environ", {"RSI_COACH_ENV": "development", "VERCEL": ""})
        environment.start()
        self.addCleanup(environment.stop)

    class FakeHandler:
        path = "/api/recruiting/areas"
        headers = {"Authorization": "Bearer test-access-token"}
        response = None

        def send_json(self, value, status=200):
            self.response = (status, value)

    def test_api_fails_closed_when_supabase_auth_is_not_configured(self):
        handler = self.FakeHandler()
        handler.path = "/api/materials"
        handler.headers = {}
        app.RequestHandler.do_GET(handler)
        self.assertEqual(handler.response[0], 503)
        self.assertEqual(handler.response[1]["error"], "Authentication is not configured")

    def test_api_rejects_an_invalid_supabase_token(self):
        original_config = (auth.server.AUTH_CONFIGURED, auth.server.SUPABASE_URL, auth.server.SUPABASE_PUBLISHABLE_KEY)
        auth.server.AUTH_CONFIGURED = True
        auth.server.SUPABASE_URL = "https://auth.example.test"
        auth.server.SUPABASE_PUBLISHABLE_KEY = "public-test-key"
        try:
            handler = self.FakeHandler()
            error = HTTPError("https://auth.example.test/auth/v1/user", 401, "Unauthorized", {}, BytesIO())
            with patch("auth.server.urlopen", side_effect=error):
                app.RequestHandler.do_GET(handler)
            self.assertEqual(handler.response[0], 401)
        finally:
            auth.server.AUTH_CONFIGURED, auth.server.SUPABASE_URL, auth.server.SUPABASE_PUBLISHABLE_KEY = original_config

    def test_auth_response_must_contain_a_uuid_user_id(self):
        original_config = (auth.server.AUTH_CONFIGURED, auth.server.SUPABASE_URL, auth.server.SUPABASE_PUBLISHABLE_KEY)
        auth.server.AUTH_CONFIGURED = True
        auth.server.SUPABASE_URL = "https://auth.example.test"
        auth.server.SUPABASE_PUBLISHABLE_KEY = "public-test-key"
        try:
            handler = self.FakeHandler()

            class FakeResponse:
                def __enter__(self):
                    return self

                def __exit__(self, *_args):
                    return None

                def read(self):
                    return b'{"id":"not-a-uuid"}'

            with patch("auth.server.urlopen", return_value=FakeResponse()):
                app.RequestHandler.do_GET(handler)
            self.assertEqual(handler.response[0], 401)
        finally:
            auth.server.AUTH_CONFIGURED, auth.server.SUPABASE_URL, auth.server.SUPABASE_PUBLISHABLE_KEY = original_config

    def test_api_runs_after_auth_returns_a_valid_user(self):
        original_config = (auth.server.AUTH_CONFIGURED, auth.server.SUPABASE_URL, auth.server.SUPABASE_PUBLISHABLE_KEY)
        auth.server.AUTH_CONFIGURED = True
        auth.server.SUPABASE_URL = "https://auth.example.test"
        auth.server.SUPABASE_PUBLISHABLE_KEY = "public-test-key"
        try:
            handler = self.FakeHandler()

            class FakeResponse:
                def __enter__(self):
                    return self

                def __exit__(self, *_args):
                    return None

                def read(self):
                    return b'{"id":"10000000-0000-4000-8000-000000000001"}'

            with patch("auth.server.urlopen", return_value=FakeResponse()):
                app.RequestHandler.do_GET(handler)
            self.assertEqual(handler.response, (200, recruiting.RECRUITING_AREAS))
        finally:
            auth.server.AUTH_CONFIGURED, auth.server.SUPABASE_URL, auth.server.SUPABASE_PUBLISHABLE_KEY = original_config

    def test_public_auth_config_lists_only_supported_oauth_providers(self):
        original_config = (auth.server.AUTH_CONFIGURED, auth.server.SUPABASE_URL, auth.server.SUPABASE_PUBLISHABLE_KEY)
        auth.server.AUTH_CONFIGURED = True
        auth.server.SUPABASE_URL = "https://auth.example.test"
        auth.server.SUPABASE_PUBLISHABLE_KEY = "public-test-key"
        try:
            handler = self.FakeHandler()
            handler.path = "/api/config"
            with patch.dict("os.environ", {"SUPABASE_OAUTH_PROVIDERS": "google,github,not-a-provider"}):
                app.RequestHandler.do_GET(handler)
            self.assertEqual(handler.response[0], 200)
            self.assertEqual(handler.response[1]["oauth_providers"], ["github", "google"])
            self.assertNotIn("secret", handler.response[1])
        finally:
            auth.server.AUTH_CONFIGURED, auth.server.SUPABASE_URL, auth.server.SUPABASE_PUBLISHABLE_KEY = original_config

    def test_provider_registry_includes_common_and_enterprise_providers(self):
        self.assertEqual(
            configured_oauth_providers("google, github, microsoft, linkedin_oidc, discord, figma"),
            ["discord", "figma", "github", "google", "linkedin_oidc"],
        )


if __name__ == "__main__":
    unittest.main()
