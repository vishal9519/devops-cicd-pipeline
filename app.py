"""A tiny dependency-free web app used to demonstrate a CI/CD pipeline.

Endpoints:
    GET /        -> service information as JSON
    GET /health  -> health status as JSON (used by Docker/Nginx checks)
"""

import json
import os
from http.server import BaseHTTPRequestHandler, HTTPServer

SERVICE_NAME = "devops-cicd-pipeline"
VERSION = os.environ.get("APP_VERSION", "1.0.0")


def root_payload() -> dict:
    """Return the payload served at the root endpoint."""
    return {
        "service": SERVICE_NAME,
        "version": VERSION,
        "message": "Deployed through a GitHub Actions CI/CD pipeline.",
        "endpoints": ["/", "/health"],
    }


def health_payload() -> dict:
    """Return the payload served at the health endpoint."""
    return {"status": "healthy", "service": SERVICE_NAME, "version": VERSION}


class Handler(BaseHTTPRequestHandler):
    """Handle GET requests for the demo service."""

    def do_GET(self):  # noqa: N802 - name required by BaseHTTPRequestHandler
        if self.path == "/health":
            payload, status = health_payload(), 200
        elif self.path == "/":
            payload, status = root_payload(), 200
        else:
            payload, status = {"error": "not found", "path": self.path}, 404

        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format, *args):  # noqa: A002 - stdlib signature
        # Keep container logs readable: one line per request.
        print(f"{self.address_string()} - {format % args}", flush=True)


def main() -> None:
    port = int(os.environ.get("PORT", "8000"))
    server = HTTPServer(("0.0.0.0", port), Handler)
    print(f"{SERVICE_NAME} v{VERSION} listening on port {port}", flush=True)
    server.serve_forever()


if __name__ == "__main__":
    main()
