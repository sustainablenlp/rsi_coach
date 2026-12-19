"""Write only the local app's required Supabase connection settings."""

import json
import shlex
import sys


APP_ENV_KEYS = {
    "SUPABASE_URL": "API_URL",
    "SUPABASE_PUBLISHABLE_KEY": "PUBLISHABLE_KEY",
    "DATABASE_URL": "DB_URL",
}


def app_env(status: object) -> dict[str, str]:
    """Accept a variable map or a stack status object with a nested env map."""
    if not isinstance(status, dict):
        raise ValueError("expected a JSON object")
    local_env = status.get("env", status)
    if not isinstance(local_env, dict):
        raise ValueError("expected env to be a JSON object")
    missing = []
    for key in APP_ENV_KEYS.values():
        value = local_env.get(key)
        if not isinstance(value, str) or not value.strip():
            missing.append(key)
    if missing:
        raise ValueError(f"missing connection settings: {', '.join(missing)}. Check that local Supabase is running.")
    return {name: local_env[key] for name, key in APP_ENV_KEYS.items()}


if __name__ == "__main__":
    try:
        settings = app_env(json.load(sys.stdin))
    except json.JSONDecodeError:
        raise SystemExit("Could not read local Supabase status: expected valid JSON") from None
    except ValueError as error:
        raise SystemExit(f"Could not read local Supabase status: {error}") from None
    for name, value in settings.items():
        print(f"{name}={shlex.quote(value)}")
