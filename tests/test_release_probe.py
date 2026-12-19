"""Regression checks for the dedicated production release probe."""

import io
import json
import unittest
from contextlib import nullcontext
from unittest.mock import MagicMock, Mock, patch

from psycopg2.errors import UndefinedColumn

import app
from auth import release, server
from database import release as release_db


REF = "abcdefghijklmnopqrst"
TOKEN = "probe-token-" * 3
OWNER = "10000000-0000-4000-8000-000000000001"
AUTH_URL = f"https://{REF}.supabase.co"
DIRECT_DSN = f"postgresql://postgres:password@db.{REF}.supabase.co/postgres"
POOLED_DSN = f"postgresql://postgres.{REF}:password@aws-0-us-east-1.pooler.supabase.com:6543/postgres"


class ReleaseProbeTests(unittest.TestCase):
    def test_target_check_refuses_wrong_or_overridden_database_host(self):
        for dsn, expected in (
            (DIRECT_DSN, True),
            (POOLED_DSN, True),
            (DIRECT_DSN.replace(REF, "x" * 20), False),
            (POOLED_DSN.replace(REF, "x" * 20), False),
            (POOLED_DSN.replace(".com:", ".com.example.test:"), False),
            (DIRECT_DSN + "?hostaddr=127.0.0.1", False),
        ):
            with self.subTest(dsn=dsn), patch.dict("os.environ", {"DATABASE_URL": dsn}, clear=True):
                self.assertIs(release_db.database_matches_project(REF), expected)

    def test_unconfigured_or_local_probe_is_unavailable(self):
        for env in ({}, {"RSI_COACH_ENV": "development", release.PROBE_TOKEN_ENV: TOKEN}):
            with self.subTest(env=env), patch.dict("os.environ", env, clear=True):
                self.assertFalse(release.release_probe_authorized("Bearer " + TOKEN))

    def test_dedicated_token_is_checked_on_release_route(self):
        encoded = json.dumps({"project_ref": REF, "check_database": False}).encode()
        handler = Mock(path="/api/release/check", rfile=io.BytesIO(encoded))
        with patch.dict("os.environ", {release.PROBE_TOKEN_ENV: TOKEN}, clear=True):
            handler.headers = {"Authorization": "Bearer wrong-token", "Content-Length": str(len(encoded))}
            app.RequestHandler.do_POST(handler)
            handler.send_json.assert_called_once_with({"error": "Not found"}, 404)
            handler.send_json.reset_mock()
            handler.headers["Authorization"] = "Bearer " + TOKEN
            with patch.object(app, "check_release_target", return_value=({"ok": True}, 200)) as check:
                app.RequestHandler.do_POST(handler)
                check.assert_called_once_with({"project_ref": REF, "check_database": False})
                handler.send_json.assert_called_once_with({"ok": True}, 200)

    def test_probe_requires_actual_boolean_before_opening_connection(self):
        with patch.object(release, "verify_release_reads") as verify:
            self.assertEqual(release.check_release_target({"project_ref": REF, "check_database": "false"})[1], 400)
            verify.assert_not_called()

    def test_valid_probe_calls_read_check_and_returns_no_runtime_configuration(self):
        env = {"DATABASE_URL": POOLED_DSN, "RSI_COACH_OWNER_USER_ID": OWNER}
        with (
            patch.dict("os.environ", env, clear=True),
            patch.multiple(server, AUTH_CONFIGURED=True, SUPABASE_URL=AUTH_URL),
            patch.object(release, "verify_release_reads") as verify,
        ):
            response = release.check_release_target({"project_ref": REF, "check_database": True})
        verify.assert_called_once_with(OWNER, check_tables=True)
        self.assertEqual(response, ({"ok": True}, 200))

    def test_read_probe_rejects_rows_outside_owner_scope(self):
        cursor = Mock()
        cursor.fetchone.side_effect = [
            {"user_id": OWNER, "db_name": "postgres", "db_role": "authenticated", "read_only": "on"},
            {"active": True},
            {"one": 1},
        ]
        with patch.object(release_db, "database_cursor", return_value=nullcontext(cursor)) as connect:
            with self.assertRaisesRegex(RuntimeError, "outside the owner scope"):
                release_db.verify_release_reads(OWNER, check_tables=True)
        connect.assert_called_once_with(read_only=True)

    def test_read_probe_runs_application_queries_for_empty_workspace(self):
        cursor = self.empty_workspace_cursor()
        with patch.object(release_db, "database_cursor", return_value=nullcontext(cursor)) as connect:
            release_db.verify_release_reads(OWNER, check_tables=True)
        connect.assert_called_once_with(read_only=True)
        queries = [call.args[0] for call in cursor.execute.call_args_list if isinstance(call.args[0], str)]
        self.assertTrue(any("FROM study_materials" in query and "notes LIKE" in query for query in queries))
        self.assertTrue(any("GROUP BY category, subcategory" in query for query in queries))
        self.assertTrue(any("FROM recruiting_opportunities" in query and "c.notes LIKE" in query for query in queries))
        self.assertTrue(any("SELECT area, value FROM recruiting_details" in query for query in queries))
        self.assertTrue(any("SELECT id, conversation_date, contact, contact_role, notes" in query for query in queries))

    def test_missing_application_read_column_fails_readiness(self):
        cursor = self.empty_workspace_cursor()

        def execute(query, *_parameters):
            if isinstance(query, str) and "FROM recruiting_conversations WHERE" in query:
                raise UndefinedColumn("notes")

        cursor.execute.side_effect = execute
        env = {"DATABASE_URL": POOLED_DSN, "RSI_COACH_OWNER_USER_ID": OWNER}
        with (
            patch.dict("os.environ", env, clear=True),
            patch.multiple(server, AUTH_CONFIGURED=True, SUPABASE_URL=AUTH_URL),
            patch.object(release_db, "database_cursor", return_value=nullcontext(cursor)),
        ):
            response = release.check_release_target({"project_ref": REF, "check_database": True})
        self.assertEqual(response, ({"error": "Release database check failed"}, 503))

    @staticmethod
    def empty_workspace_cursor():
        cursor = MagicMock()
        cursor.fetchone.side_effect = [
            {"user_id": OWNER, "db_name": "postgres", "db_role": "authenticated", "read_only": "on"},
            *({"active": True}, None) * 4,
            {"total": 0},
            None,
            {"total": 0},
        ]
        cursor.fetchall.return_value = []
        return cursor
