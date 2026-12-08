"""GET /jobs?city=Pune&q=analyst  ->  JSON list, newest first.

Run:  python -m jobfeed.server        (listens on http://localhost:8000, or $PORT)
Extra params: fresher_only=false to include experienced roles.
Standard library only, so there is nothing to install.
"""
import json, os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit, parse_qs

from jobfeed.feed import load, search

JOBS = load()

class Handler(BaseHTTPRequestHandler):
    def _send(self, status, payload):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        url = urlsplit(self.path)
        if url.path.rstrip("/") != "/jobs":
            return self._send(404, {"error": "not found, try GET /jobs?city=Pune&q=analyst"})
        p = {k: v[-1] for k, v in parse_qs(url.query).items()}
        fresher_only = p.get("fresher_only", "true").lower() not in ("false", "0", "no")
        self._send(200, search(JOBS, city=p.get("city"), role_contains=p.get("q"), fresher_only=fresher_only))

    def log_message(self, *args):
        pass

def make_server(port=None):
    return ThreadingHTTPServer(("0.0.0.0", int(port if port is not None else os.environ.get("PORT", 8000))), Handler)

if __name__ == "__main__":
    srv = make_server()
    print(f"Serving on http://localhost:{srv.server_address[1]}/jobs?city=Pune&q=analyst")
    srv.serve_forever()
