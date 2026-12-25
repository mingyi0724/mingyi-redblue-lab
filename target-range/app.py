#!/usr/bin/env python3
"""Mingyi red/blue target range: intentionally vulnerable, fake data only.

Binds 127.0.0.1 only. Never expose to a public network: it is a practice
target for the owner's own tools, with seeded fake records and no real
credentials, files, or command execution.
"""
import sqlite3
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs

DB = sqlite3.connect(":memory:", check_same_thread=False)
DB.executescript(
    """
    CREATE TABLE items(id INTEGER PRIMARY KEY, name TEXT, note TEXT);
    INSERT INTO items VALUES(1,'apple','fake fruit'),(2,'banana','fake fruit'),(3,'flag-note','FAKE{range_only}');
    CREATE TABLE users(id INTEGER PRIMARY KEY, name TEXT, role TEXT);
    INSERT INTO users VALUES(1,'alice','user'),(2,'bob','user'),(3,'admin','admin');
    """
)

PAGES = {
    "/": "<h1>Mingyi Target Range</h1><p>fake data only</p><a href='/search?q=test'>search</a> <a href='/item?id=1'>item</a> <a href='/login'>login</a>",
    "/login": "<h1>Login</h1><form method='POST'><input name='u'><input name='p' type='password'><input type='submit'></form><!-- demo account hint in range notes -->",
    "/admin": "<h1>Admin</h1><p>fake admin panel, no auth on purpose</p>",
    "/backup/": "<h1>Index of /backup/</h1><p>old-notes.txt (fake)</p>",
    "/robots.txt": "User-agent: *\nDisallow: /admin\nDisallow: /backup/\n",
}


class H(BaseHTTPRequestHandler):
    server_version = "MingyiRange/1.0"
    sys_version = ""

    def log_message(self, *a):
        pass

    def send_html(self, body, code=200, ctype="text/html; charset=utf-8"):
        data = body.encode()
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        # Intentionally no security headers: blue-team finding to detect.
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        u = urlparse(self.path)
        q = parse_qs(u.query)
        if u.path in PAGES:
            ctype = "text/plain" if u.path.endswith(".txt") else "text/html; charset=utf-8"
            return self.send_html(PAGES[u.path], ctype=ctype)
        if u.path == "/search":
            term = q.get("q", [""])[0]
            # Intentional reflected XSS (localhost range only).
            return self.send_html(f"<h1>Results for {term}</h1><p>no fake results</p>")
        if u.path == "/item":
            raw = q.get("id", ["1"])[0]
            try:
                # Intentional SQL injection against in-memory fake DB.
                rows = DB.execute(f"SELECT id,name,note FROM items WHERE id={raw}").fetchall()
                body = "<br>".join(f"{r[0]} {r[1]} {r[2]}" for r in rows) or "not found"
            except Exception as e:
                body = f"SQL error: {e}"
            return self.send_html(f"<h1>Item</h1><p>{body}</p>")
        if u.path == "/user":
            raw = q.get("id", ["1"])[0]
            try:
                rows = DB.execute("SELECT id,name,role FROM users WHERE id=?", (raw,)).fetchall()
                body = "<br>".join(f"{r[0]} {r[1]} {r[2]}" for r in rows) or "not found"
            except Exception as e:
                body = f"error: {e}"
            # Intentional IDOR: any id readable without auth.
            return self.send_html(f"<h1>User</h1><p>{body}</p>")
        return self.send_html("<h1>404</h1>", 404)

    def do_POST(self):
        length = int(self.headers.get("Content-Length") or 0)
        body = self.rfile.read(length).decode(errors="ignore")
        if urlparse(self.path).path == "/login":
            # Intentional weak demo credential, fake account only.
            if "u=admin" in body and "p=admin123" in body:
                return self.send_html("<h1>Welcome admin (fake)</h1>")
            return self.send_html("<h1>Login failed</h1>", 401)
        return self.send_html("<h1>404</h1>", 404)


if __name__ == "__main__":
    ThreadingHTTPServer(("127.0.0.1", 18080), H).serve_forever()
