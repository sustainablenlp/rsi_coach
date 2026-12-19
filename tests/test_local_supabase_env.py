"""Check the local Supabase status shapes accepted by the Dev launcher."""

import json
import subprocess
import sys
import unittest
from pathlib import Path


EXPORTER = Path(__file__).resolve().parents[1] / "scripts" / "export-local-supabase-env.py"
STATUS_VARS = {
    "API_URL": "http://127.0.0.1:54321",
    "PUBLISHABLE_KEY": "public-test-key",
    "DB_URL": "postgresql://postgres:local@127.0.0.1:54322/postgres",
    "SECRET_KEY": "private-test-key",
    "SERVICE_ROLE_KEY": "service-role-test-key",
}


class LocalSupabaseEnvTests(unittest.TestCase):
    def test_flat_and_nested_formats_export_only_app_settings(self):
        for status in (STATUS_VARS, {"env": STATUS_VARS}):
            with self.subTest(nested="env" in status):
                result = self.export(json.dumps(status))
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(result.stdout.splitlines(), [
                    f"SUPABASE_URL={STATUS_VARS['API_URL']}",
                    f"SUPABASE_PUBLISHABLE_KEY={STATUS_VARS['PUBLISHABLE_KEY']}",
                    f"DATABASE_URL={STATUS_VARS['DB_URL']}",
                ])

    def test_missing_settings_do_not_produce_partial_output(self):
        result = self.export('{"API_URL": "http://127.0.0.1:54321"}')
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse(result.stdout)
        self.assertIn("missing connection settings: PUBLISHABLE_KEY, DB_URL", result.stderr)

    def test_invalid_json_does_not_echo_input(self):
        result = self.export("private-test-key")
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse(result.stdout)
        self.assertIn("expected valid JSON", result.stderr)
        self.assertNotIn("private-test-key", result.stderr)

    @staticmethod
    def export(status):
        return subprocess.run([sys.executable, str(EXPORTER)], input=status, capture_output=True, text=True)
