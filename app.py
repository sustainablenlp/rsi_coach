#!/usr/bin/env python3
"""Route HTTP requests for local Dev and the Vercel API function."""

import json
import logging
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import recruiting
import study
from auth.release import check_release_target, release_probe_authorized
from auth.server import authenticated_api_request, public_auth_config
from database import require_database_url


ROOT = Path(__file__).parent
HOST = os.environ.get("RSI_COACH_HOST", "127.0.0.1")
PORT = int(os.environ.get("RSI_COACH_PORT", "8000"))
MAX_JSON_BYTES = 1_000_000
logger = logging.getLogger(__name__)

HTML = "text/html; charset=utf-8"
CSS = "text/css; charset=utf-8"
JS = "text/javascript; charset=utf-8"
STATIC_ASSETS = {
    "/": ("frontend/index.html", HTML),
    "/index.html": ("frontend/index.html", HTML),
    "/frontend/styles.css": ("frontend/styles.css", CSS),
    "/frontend/study-library.css": ("frontend/study-library.css", CSS),
    "/frontend/app.js": ("frontend/app.js", JS),
    "/frontend/study.js": ("frontend/study.js", JS),
    "/frontend/recruiting.js": ("frontend/recruiting.js", JS),
    "/frontend/presentation.js": ("frontend/presentation.js", JS),
    "/frontend/auth/client.js": ("frontend/auth/client.js", JS),
}


def json_body(handler: BaseHTTPRequestHandler) -> dict:
    length = int(handler.headers.get("Content-Length", "0"))
    if not 0 <= length <= MAX_JSON_BYTES:
        raise ValueError("Invalid request body length")
    value = json.loads(handler.rfile.read(length) or b"{}")
    if not isinstance(value, dict):
        raise ValueError("Expected a JSON object")
    return value


def request_route_label(path: str) -> str:
    """Use fixed route labels, never the raw request target or its query."""
    path = path.partition("?")[0]
    if path in STATIC_ASSETS or path in (
        "/api/config", "/api/materials", "/api/categories", "/api/stats",
        "/api/recruiting", "/api/recruiting/areas", "/api/release/check",
    ):
        return path
    parts = path.strip("/").split("/")
    if len(parts) == 3 and parts[0] == "api" and parts[1] in ("materials", "recruiting") and parts[2].isdigit():
        return "/api/materials/:id" if parts[1] == "materials" else "/api/recruiting/:id"
    if len(parts) == 4 and parts[:2] == ["api", "recruiting"] and parts[2].isdigit() and parts[3] == "conversations":
        return "/api/recruiting/:id/conversations"
    return "other"


class RequestHandler(BaseHTTPRequestHandler):
    def log_request(self, code="-", size="-") -> None:
        # The base handler logs the complete request target, including query values.
        method = self.command if self.command in ("GET", "POST", "PUT", "HEAD", "OPTIONS", "DELETE", "PATCH") else "other"
        self.log_message("%s %s status=%s", method, request_route_label(getattr(self, "path", "")), code)

    def log_error(self, format, *args) -> None:
        # Malformed HTTP requests can include untrusted data in parser errors.
        self.log_message("HTTP request error")

    def send_json(self, value: object, status: int = 200) -> None:
        payload = json.dumps(value, default=str).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def send_record(self, record, missing: str, status: int = 200) -> None:
        if record is None:
            self.send_json({"error": missing}, 404)
        else:
            self.send_json(record, status)

    @authenticated_api_request
    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        path = parsed.path
        query = parse_qs(parsed.query)
        if path in STATIC_ASSETS:
            asset, content_type = STATIC_ASSETS[path]
            self.serve_file(ROOT / asset, content_type)
        elif path == "/api/config":
            config = public_auth_config()
            if config is None:
                self.send_json({"error": "Authentication is not configured"}, 503)
            else:
                self.send_json(config)
        elif path == "/api/materials":
            self.send_json(study.list_materials(query))
        elif path == "/api/categories":
            self.send_json(study.list_categories())
        elif path == "/api/stats":
            self.send_json({"total": study.count_materials(), "opportunities": recruiting.count_opportunities()})
        elif path == "/api/recruiting/areas":
            self.send_json(recruiting.RECRUITING_AREAS)
        elif path == "/api/recruiting":
            self.send_json(recruiting.list_opportunities(query))
        else:
            parts = path.strip("/").split("/")
            if len(parts) == 3 and parts[:2] == ["api", "recruiting"] and parts[2].isdigit():
                self.send_record(recruiting.get_opportunity(int(parts[2])), "Opportunity not found")
            else:
                self.send_json({"error": "Not found"}, 404)

    def do_POST(self) -> None:
        route = request_route_label(self.path)
        logger.warning(
            "POST received: route=%s authorization_present=%s",
            route, bool(self.headers.get("Authorization")),
        )
        if urlparse(self.path).path == "/api/release/check":
            if not release_probe_authorized(self.headers.get("Authorization", "")):
                self.send_json({"error": "Not found"}, 404)
                return
            try:
                payload = json_body(self)
            except ValueError:
                self.send_json({"error": "Expected a JSON object"}, 400)
                return
            response, status = check_release_target(payload)
            self.send_json(response, status)
            return
        self._handle_application_post()

    @authenticated_api_request
    def _handle_application_post(self) -> None:
        path = urlparse(self.path).path
        parts = path.strip("/").split("/")
        try:
            if path == "/api/materials":
                self.send_json(study.create_material(json_body(self)), 201)
            elif path == "/api/recruiting":
                self.send_json(recruiting.create_opportunity(json_body(self)), 201)
            elif len(parts) == 4 and parts[:2] == ["api", "recruiting"] and parts[2].isdigit() and parts[3] == "conversations":
                record = recruiting.create_conversation(int(parts[2]), json_body(self))
                self.send_record(record, "Opportunity not found", 201)
            else:
                self.send_json({"error": "Not found"}, 404)
        except ValueError as error:
            self.send_json({"error": str(error)}, 400)

    @authenticated_api_request
    def do_PUT(self) -> None:
        parts = urlparse(self.path).path.strip("/").split("/")
        try:
            if len(parts) == 3 and parts[:2] == ["api", "materials"]:
                record = study.update_material(int(parts[2]), json_body(self))
                self.send_record(record, "Study material not found")
            elif len(parts) == 3 and parts[:2] == ["api", "recruiting"] and parts[2].isdigit():
                record = recruiting.update_opportunity(int(parts[2]), json_body(self))
                self.send_record(record, "Opportunity not found")
            else:
                self.send_json({"error": "Not found"}, 404)
        except ValueError as error:
            self.send_json({"error": str(error)}, 400)

    def serve_file(self, path: Path, content_type: str) -> None:
        payload = path.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)


if __name__ == "__main__":
    try:
        require_database_url()
    except RuntimeError as error:
        raise SystemExit(str(error)) from error
    print(f"RSI Coach ready at http://{HOST}:{PORT} (database: Supabase PostgreSQL)")
    ThreadingHTTPServer((HOST, PORT), RequestHandler).serve_forever()
