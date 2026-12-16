"""User-scoped PostgreSQL transactions for local and hosted Supabase."""

import json
import os
from contextlib import closing, contextmanager
from contextvars import ContextVar

import psycopg2
from psycopg2.extras import RealDictCursor


_authenticated_user_id = ContextVar("authenticated_user_id", default=None)


@contextmanager
def authenticated_user(user_id):
    """Bind the verified Supabase Auth user to this request."""
    token = _authenticated_user_id.set(user_id)
    try:
        yield
    finally:
        _authenticated_user_id.reset(token)


def current_user_id():
    """Return the verified user bound to this request."""
    user_id = _authenticated_user_id.get()
    if not user_id:
        raise RuntimeError("A verified user is required for database access")
    return user_id


def require_database_url() -> str:
    """Require an explicit PostgreSQL connection string in every environment."""
    url = os.environ.get("DATABASE_URL")
    if not url:
        raise RuntimeError("Set DATABASE_URL or start the local stack with make run-dev")
    return url


@contextmanager
def database_cursor():
    """Yield a PostgreSQL cursor in a transaction governed by Supabase RLS."""
    user_id = current_user_id()
    with closing(psycopg2.connect(require_database_url())) as connection:
        with connection, connection.cursor(cursor_factory=RealDictCursor) as cursor:
            cursor.execute("SET LOCAL ROLE authenticated")
            cursor.execute(
                "SELECT set_config('request.jwt.claims', %s, true)",
                (json.dumps({"sub": user_id, "role": "authenticated"}),),
            )
            cursor.execute(
                "SELECT set_config('request.jwt.claim.sub', %s, true)", (user_id,)
            )
            yield cursor
