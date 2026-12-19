"""Smoke-check the release build and function entry point using local Supabase."""

import importlib.util
import json
import os
import runpy
import shutil
import subprocess
import sys
from contextlib import contextmanager
from http.server import ThreadingHTTPServer
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread
from urllib.error import HTTPError
from urllib.parse import urlsplit
from urllib.request import Request, urlopen
from uuid import UUID, uuid4


ROOT = Path(__file__).resolve().parents[1]
FUNCTION = ROOT / "api" / "[...path].py"
LOOPBACK_HOSTS = {"localhost", "127.0.0.1", "::1"}
REQUEST_TIMEOUT = 5


def local_settings() -> tuple[dict[str, str], str]:
    status = subprocess.run(
        ["./scripts/supabase.sh", "status", "--output-format", "json"],
        cwd=ROOT, capture_output=True, timeout=30,
    )
    if status.returncode:
        raise RuntimeError("Could not read local Supabase status. Check that Docker and local Supabase are running.")
    exporter = runpy.run_path(str(ROOT / "scripts" / "export-local-supabase-env.py"))
    status_data = json.loads(status.stdout)
    settings = exporter["app_env"](status_data)
    if any(urlsplit(settings[key]).hostname not in LOOPBACK_HOSTS for key in ("SUPABASE_URL", "DATABASE_URL")):
        raise RuntimeError("Deployment checks require local Supabase endpoints")
    admin_key = status_data.get("env", status_data).get("SERVICE_ROLE_KEY")
    if not isinstance(admin_key, str) or not admin_key:
        raise RuntimeError("Local Supabase status did not provide a service role key for test account cleanup")
    return settings, admin_key


def check_static_build(assets: dict) -> None:
    config = json.loads((ROOT / "vercel.json").read_text())
    with TemporaryDirectory(prefix="rsi-vercel-check-") as directory:
        workspace = Path(directory).resolve()
        shutil.copytree(ROOT / "frontend", workspace / "frontend")
        subprocess.run(config["buildCommand"], shell=True, cwd=workspace, check=True, timeout=30)
        output = (workspace / config["outputDirectory"]).resolve()
        if not output.is_relative_to(workspace):
            raise RuntimeError("Vercel output must stay in the build directory")
        for route, (source_path, _) in assets.items():
            deployed = output / (route.lstrip("/") or "index.html")
            if not deployed.is_file() or deployed.read_bytes() != (ROOT / source_path).read_bytes():
                raise RuntimeError(f"Vercel build is missing or changed asset {route}")


@contextmanager
def local_access_token(settings: dict[str, str], admin_key: str):
    """Create a confirmed local test account and remove it after the smoke check."""
    auth_url = settings["SUPABASE_URL"].rstrip("/") + "/auth/v1"
    suffix = uuid4().hex
    signup = Request(
        auth_url + "/signup",
        data=json.dumps({"email": f"deploy-check-{suffix}@example.com", "password": f"Local!{uuid4().hex}"}).encode(),
        headers={"apikey": settings["SUPABASE_PUBLISHABLE_KEY"], "Content-Type": "application/json"},
    )
    with urlopen(signup, timeout=REQUEST_TIMEOUT) as response:
        session = json.load(response)
    user_id = UUID(session.get("user", session)["id"])
    try:
        token = session.get("access_token")
        if not isinstance(token, str) or not token:
            raise RuntimeError("Local signup returned no session. Check that local email confirmations are disabled.")
        yield token
    finally:
        cleanup = Request(
            f"{auth_url}/admin/users/{user_id}", method="DELETE",
            headers={"apikey": admin_key, "Authorization": f"Bearer {admin_key}"},
        )
        with urlopen(cleanup, timeout=REQUEST_TIMEOUT):
            pass


def check_function(handler, settings: dict[str, str], admin_key: str) -> None:
    with ThreadingHTTPServer(("127.0.0.1", 0), handler) as server:
        thread = Thread(target=server.serve_forever)
        thread.start()
        base = f"http://127.0.0.1:{server.server_port}"
        try:
            with urlopen(base + "/api/config", timeout=REQUEST_TIMEOUT) as response:
                config = json.load(response)
            if config.get("supabase_url") != settings["SUPABASE_URL"].rstrip("/") or not config.get("allow_password"):
                raise RuntimeError("Vercel handler did not start with local Auth configuration")
            paths = ("/api/materials", "/api/recruiting")
            for path in paths:
                try:
                    with urlopen(base + path, timeout=REQUEST_TIMEOUT):
                        pass
                except HTTPError as error:
                    if error.code == 401:
                        continue
                    raise
                raise RuntimeError(f"Expected unauthenticated requests to {path} to return 401")
            with local_access_token(settings, admin_key) as token:
                for path in paths:
                    request = Request(base + path, headers={"Authorization": f"Bearer {token}"})
                    with urlopen(request, timeout=REQUEST_TIMEOUT) as response:
                        if json.load(response) != []:
                            raise RuntimeError(f"Expected {path} to return an empty list for the new account")
        finally:
            server.shutdown()
            thread.join()


def main() -> None:
    settings, admin_key = local_settings()
    os.environ.update(settings)
    os.environ["RSI_COACH_ENV"] = "development"
    sys.path.insert(0, str(ROOT))
    from app import STATIC_ASSETS

    check_static_build(STATIC_ASSETS)
    spec = importlib.util.spec_from_file_location("vercel_entrypoint", FUNCTION)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    check_function(module.handler, settings, admin_key)
    print("Vercel static build and authenticated Study and Recruiting database reads passed.")


if __name__ == "__main__":
    try:
        main()
    except (RuntimeError, ValueError, KeyError, OSError, subprocess.SubprocessError) as error:
        raise SystemExit(f"Deployment check failed: {error}") from None
