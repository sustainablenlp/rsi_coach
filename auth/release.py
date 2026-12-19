"""Authorize and run the dedicated production release check."""

import hmac
import logging
import os

import psycopg2

from auth import server
from database.release import PROJECT_REF_PATTERN, database_matches_project, verify_release_reads


PROBE_TOKEN_ENV = "RSI_COACH_RELEASE_PROBE_TOKEN"
MIN_PROBE_TOKEN_LENGTH = 32
logger = logging.getLogger(__name__)


def release_probe_authorized(authorization: str) -> bool:
    """Accept only the dedicated token under hosted auth policy."""
    expected = os.environ.get(PROBE_TOKEN_ENV, "")
    scheme, _, supplied = authorization.partition(" ")
    production = server.production_auth()
    token_configured = len(expected) >= MIN_PROBE_TOKEN_LENGTH
    bearer_valid = scheme.lower() == "bearer"
    token_matches = hmac.compare_digest(supplied.encode(), expected.encode())
    authorized = production and token_configured and bearer_valid and token_matches
    if not authorized:
        logger.warning(
            "Release probe rejected: production=%s token_present=%s "
            "token_length_valid=%s header_present=%s bearer_valid=%s token_matches=%s",
            production,
            bool(expected),
            token_configured,
            bool(authorization),
            bearer_valid,
            token_matches,
        )
    return authorized


def check_release_target(payload: dict) -> tuple[dict, int]:
    """Return only probe success or a safe error without disclosing runtime values."""
    project_ref = payload.get("project_ref")
    check_database = payload.get("check_database")
    if (
        not isinstance(project_ref, str)
        or not PROJECT_REF_PATTERN.fullmatch(project_ref)
        or not isinstance(check_database, bool)
    ):
        return {"error": "Expected a project ref and a boolean check_database"}, 400
    owner_id = server.production_owner_id()
    try:
        if (
            not server.AUTH_CONFIGURED
            or not owner_id
            or server.SUPABASE_URL != f"https://{project_ref}.supabase.co"
            or not database_matches_project(project_ref)
        ):
            return {"error": "Release target is not configured for the selected Supabase project"}, 503
        verify_release_reads(owner_id, check_tables=check_database)
    except (RuntimeError, psycopg2.Error) as error:
        logger.warning("Release database probe failed (%s)", type(error).__name__)
        return {"error": "Release database check failed"}, 503
    return {"ok": True}, 200
