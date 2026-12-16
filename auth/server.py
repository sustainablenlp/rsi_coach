"""Server-side Supabase Auth validation and public configuration."""

from __future__ import annotations

import json
import os
import uuid
from functools import wraps
from urllib.error import HTTPError, URLError
from urllib.parse import urlparse
from urllib.request import Request, urlopen

from auth.providers import configured_oauth_providers
from database import authenticated_user


SUPABASE_URL = os.environ.get("SUPABASE_URL", "").rstrip("/")
SUPABASE_PUBLISHABLE_KEY = os.environ.get("SUPABASE_PUBLISHABLE_KEY") or os.environ.get("SUPABASE_ANON_KEY", "")
AUTH_CONFIGURED = bool(os.environ.get("DATABASE_URL") and SUPABASE_URL and SUPABASE_PUBLISHABLE_KEY)
AUTH_REQUEST_TIMEOUT_SECONDS = 5
PRODUCTION_OAUTH_PROVIDERS = ("github", "google")


def oauth_providers() -> list[str]:
    """Return only supported OAuth providers enabled for this deployment."""
    return configured_oauth_providers(os.environ.get("SUPABASE_OAUTH_PROVIDERS", ""))


def production_auth() -> bool:
    """Require owner-only sign-in unless local Dev was explicitly selected."""
    return os.environ.get("VERCEL") == "1" or os.environ.get("RSI_COACH_ENV") != "development"


def production_owner_id() -> str | None:
    """Read the approved Supabase user ID from server configuration."""
    try:
        return str(uuid.UUID(os.environ.get("RSI_COACH_OWNER_USER_ID", "")))
    except ValueError:
        return None


def public_auth_config() -> dict | None:
    """Return browser settings only when this environment can accept sessions."""
    production = production_auth()
    if not AUTH_CONFIGURED or (production and not production_owner_id()):
        return None
    return {
        "supabase_url": SUPABASE_URL,
        "supabase_publishable_key": SUPABASE_PUBLISHABLE_KEY,
        "oauth_providers": list(PRODUCTION_OAUTH_PROVIDERS) if production else oauth_providers(),
        "allow_password": not production,
    }


def authenticated_api_request(method):
    """Validate each API bearer token and scope database work to that user."""
    @wraps(method)
    def wrapped(handler):
        path = urlparse(handler.path).path
        if not path.startswith("/api/") or (method.__name__ == "do_GET" and path == "/api/config"):
            return method(handler)
        production = production_auth()
        owner_id = production_owner_id() if production else None
        if not AUTH_CONFIGURED or (production and not owner_id):
            handler.send_json({"error": "Authentication is not configured"}, 503)
            return
        authorization = handler.headers.get("Authorization", "")
        scheme, _, access_token = authorization.partition(" ")
        if scheme.lower() != "bearer" or not access_token:
            handler.send_json({"error": "Sign in to continue"}, 401)
            return
        auth_request = Request(
            SUPABASE_URL + "/auth/v1/user",
            headers={"apikey": SUPABASE_PUBLISHABLE_KEY, "Authorization": "Bearer " + access_token},
        )
        try:
            with urlopen(auth_request, timeout=AUTH_REQUEST_TIMEOUT_SECONDS) as response:
                user = json.loads(response.read())
        except HTTPError as error:
            status = 401 if error.code == 401 else 503
            message = "Your session could not be verified. Sign in again." if status == 401 else "Authentication is temporarily unavailable."
            handler.send_json({"error": message}, status)
            return
        except (URLError, TimeoutError, json.JSONDecodeError):
            handler.send_json({"error": "Authentication is temporarily unavailable."}, 503)
            return
        user_id = user.get("id") if isinstance(user, dict) else None
        try:
            user_id = str(uuid.UUID(user_id))
        except (TypeError, ValueError, AttributeError):
            handler.send_json({"error": "Your session could not be verified. Sign in again."}, 401)
            return
        if production and user_id != owner_id:
            handler.send_json({"error": "This account does not have access to this workspace."}, 403)
            return
        with authenticated_user(user_id):
            return method(handler)
    return wrapped
