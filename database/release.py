"""Check the Supabase target and app reads inside the release probe."""

import os
import re

from psycopg2 import sql
from psycopg2.extensions import parse_dsn

import recruiting
import study
from database.postgres import authenticated_user, database_cursor, require_database_url


PROJECT_REF_PATTERN = re.compile(r"[a-z0-9]{20}")
POOLER_HOST_PATTERN = re.compile(r"[a-z0-9-]+\.pooler\.supabase\.com")
CONNECTION_OVERRIDE_OPTIONS = ("hostaddr", "service", "options")
CONNECTION_OVERRIDE_ENV = ("PGHOSTADDR", "PGSERVICE", "PGOPTIONS")
APP_TABLES = (
    "study_materials", "recruiting_opportunities",
    "recruiting_details", "recruiting_conversations",
)


def database_matches_project(project_ref: str) -> bool:
    """Accept the dashboard DSN forms that explicitly pin a Supabase project."""
    if not PROJECT_REF_PATTERN.fullmatch(project_ref):
        return False
    params = parse_dsn(require_database_url())
    if (
        any(option in params for option in CONNECTION_OVERRIDE_OPTIONS)
        or any(os.environ.get(key) for key in CONNECTION_OVERRIDE_ENV)
        or params.get("dbname") != "postgres"
    ):
        return False
    host = params.get("host", "")
    role, separator, ref = params.get("user", "").rpartition(".")
    return host == f"db.{project_ref}.supabase.co" or (
        POOLER_HOST_PATTERN.fullmatch(host) is not None
        and separator == "."
        and bool(role)
        and ref == project_ref
    )


def verify_release_reads(owner_id: str, *, check_tables: bool) -> None:
    """Verify connection identity and optionally run the app's reads under owner RLS."""
    with authenticated_user(owner_id), database_cursor(read_only=True) as cursor:
        cursor.execute(
            "SELECT auth.uid()::text AS user_id, current_database() AS db_name, "
            "current_user AS db_role, current_setting('transaction_read_only') AS read_only"
        )
        if cursor.fetchone() != {
            "user_id": owner_id, "db_name": "postgres", "db_role": "authenticated", "read_only": "on",
        }:
            raise RuntimeError("Release database session does not have the expected scope")
        if not check_tables:
            return
        for table in APP_TABLES:
            cursor.execute("SELECT row_security_active(%s::regclass) AS active", (f"public.{table}",))
            if not cursor.fetchone()["active"]:
                raise RuntimeError("Release database table does not enforce row ownership")
            cursor.execute(
                sql.SQL("SELECT 1 FROM {} WHERE user_id IS DISTINCT FROM auth.uid() LIMIT 1")
                .format(sql.Identifier("public", table))
            )
            if cursor.fetchone() is not None:
                raise RuntimeError("Release database table exposes a row outside the owner scope")
        study.verify_read_queries(cursor)
        recruiting.verify_read_queries(cursor)
