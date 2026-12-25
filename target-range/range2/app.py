#!/usr/bin/env python3
"""Range 2: auth/API flaws. Localhost only, fake data, no real file/command access.

Seeded: path traversal over a fake file map, open redirect, permissive CORS,
JWT with weak secret + alg confusion check, verbose errors, sensitive data
in JS, no rate limit on login, mass assignment on profile update.
"""
import base64, hashlib, hmac, json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs

FAKE_FILES = {
    "public/readme.txt": "hello from range2",
    "private/notes.txt": "FAKE{traversal_practice}",
    "private/config.txt": "demo_key=FAKE-ONLY",
}
SECRET = b"secret"  # intentionally weak JWT secret
PROFILE = {"name": "alice", "role": "user"}


def b64u(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode()


def make_jwt(payload):
    head = b64u(json.dumps({"alg": "HS256", "typ": "JWT"}).encode())
    body = b64u(json.dumps(payload).encode())
    sig = b64u(hmac.new(SECRET, f"{head}.{body}".encode(), hashlib.sha256).digest())
    return f"{head}.{body}.{sig}"


class H(BaseHTTPRequestHandler):
    server_version = "MingyiRange2/1.0"
    sys_version = ""

    def log_message(self, *a):
        pass

    def send_body(self, body, code=200, ctype="text/html; charset=utf-8", extra=None):
        data = body.encode() if isinstance(body, str) else body
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Access-Control-Allow-Origin", "*")  # permissive CORS
        self.send_header("Access-Control-Allow-Credentials", "true")
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        u = urlparse(self.path)
        q = parse_qs(u.query)
        if u.path == "/":
            return self.send_body("<h1>Range 2</h1><script src='/app.js'></script>")
        if u.path == "/app.js":
            return self.send_body("const API_KEY='FAKE-ONLY-DEMO'; fetch('/api/profile');", ctype="application/javascript")
        if u.path == "/file":
            name = q.get("name", ["public/readme.txt"])[0]
            # Fake-map traversal: ../private/... resolves inside the map only.
            key = name.replace("../", "").lstrip("/")
            if key in FAKE_FILES:
                return self.send_body(FAKE_FILES[key], ctype="text/plain")
            return self.send_body(f"not found: {name} (tried {key})", 404, "text/plain")
        if u.path == "/redirect":
            target = q.get("to", ["/"])[0]
            return self.send_body("", 302, extra={"Location": target})
        if u.path == "/api/token":
            return self.send_body(json.dumps({"token": make_jwt({"user": "alice", "role": "user"})}), ctype="application/json")
        if u.path == "/api/profile":
            return self.send_body(json.dumps(PROFILE), ctype="application/json")
        if u.path == "/api/debug":
            return self.send_body("Traceback (fake): app.py line 42, SECRET hint: dictionary word", 500, "text/plain")
        return self.send_body("<h1>404</h1>", 404)

    def do_POST(self):
        length = int(self.headers.get("Content-Length") or 0)
        raw = self.rfile.read(length).decode(errors="ignore")
        path = urlparse(self.path).path
        if path == "/api/profile":
            try:
                data = json.loads(raw or "{}")
            except Exception:
                data = {}
            PROFILE.update(data)  # mass assignment: role can be overwritten
            return self.send_body(json.dumps(PROFILE), ctype="application/json")
        if path == "/login":
            if "u=alice" in raw and "p=wonderland" in raw:
                return self.send_body(json.dumps({"token": make_jwt({"user": "alice", "role": PROFILE["role"]})}), ctype="application/json")
            return self.send_body("login failed", 401, "text/plain")  # no lockout/rate limit
        return self.send_body("<h1>404</h1>", 404)


if __name__ == "__main__":
    ThreadingHTTPServer(("127.0.0.1", 18081), H).serve_forever()
