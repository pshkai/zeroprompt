"""Loopback-only ZeroPrompt interface and API; connected text generation."""
import argparse
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit, unquote
import mimetypes
from hybrid_router import Classifier, analyze, VERSION
from scope_guard import SCOPE_VERSION
from selector import route_request, VERSION as SELECTOR_VERSION
from profile_registry import parse_json
from connected_runtime import execute, catalog

STATIC_ROOT = Path(__file__).resolve().parents[1] / "dist"


def make_handler():
    classifier = Classifier()

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *_):
            pass  # Never log request text.

        def respond(self, status, value):
            data = json.dumps(value, allow_nan=False).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            try:
                self.wfile.write(data)
            except (BrokenPipeError, ConnectionResetError, TimeoutError):
                pass

        def do_GET(self):
            path = urlsplit(self.path).path
            if path == "/api/models":
                return self.respond(200, catalog())
            if path == "/health":
                return self.respond(200, dict(status="ok", version=VERSION,
                                             scope_version=SCOPE_VERSION,
                                             selector_version=SELECTOR_VERSION,
                                             live_provider_calls=True, mode="connected_api", local_only=False, frontend_connected=True))
            try:
                target = (STATIC_ROOT / (unquote(path).lstrip("/") or "index.html")).resolve()
                if not target.is_relative_to(STATIC_ROOT.resolve()) or not target.is_file():
                    return self.respond(404, dict(error="File not found."))
                content = target.read_bytes()
            except (OSError, ValueError):
                return self.respond(404, dict(error="File not found."))
            content_type = {".js": "text/javascript; charset=utf-8", ".css": "text/css; charset=utf-8",
                            ".html": "text/html; charset=utf-8", ".svg": "image/svg+xml"}.get(target.suffix)
            self.send_response(200)
            self.send_header("Content-Type", content_type or mimetypes.guess_type(str(target))[0] or "application/octet-stream")
            self.send_header("Content-Length", str(len(content)))
            self.send_header("Cache-Control", "no-cache")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.end_headers()
            self.wfile.write(content)

        def do_POST(self):
            if self.path not in ["/classify", "/constraints", "/route", "/ui/route"]:
                return self.respond(404, dict(error="Endpoint not found."))
            if self.headers.get("Origin") not in [None, "http://" + self.headers.get("Host", "")]:
                return self.respond(403, dict(error="Cross-origin requests are not enabled."))
            if self.headers.get_content_type() != "application/json":
                return self.respond(415, dict(error="Use application/json."))
            try:
                length = int(self.headers.get("Content-Length", "0"))
                if not 0 < length <= 512000:
                    return self.respond(413, dict(error="Request body must be 1 to 512000 bytes."))
                self.connection.settimeout(10)
                body = self.rfile.read(length)
                if len(body) != length:
                    return self.respond(400, dict(error="Incomplete request body."))
                request = parse_json(body) if self.path in ("/route", "/ui/route") else json.loads(body)
                if not isinstance(request, dict):
                    raise ValueError("Request must be an object.")
                if self.path in ("/route", "/ui/route"):
                    result = execute(request, classifier) if self.path == "/ui/route" else route_request(request, classifier)
                else:
                    result = classifier.predict(request.get("prompt")) if self.path == "/classify" else analyze(request, classifier)
                self.respond(503 if result.get("status") in ("configuration_error", "generation_error", "busy", "budget_blocked") else 200, result)
            except (ValueError, KeyError, TypeError, TimeoutError) as error:
                self.respond(400, dict(error=str(error)))

    return Handler


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8766)
    args = parser.parse_args()
    server = ThreadingHTTPServer(("127.0.0.1", args.port), make_handler())
    print(f"ZeroPrompt: http://127.0.0.1:{args.port} (connected API answers; $2 testing cap)")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
