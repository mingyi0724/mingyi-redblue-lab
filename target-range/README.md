# Mingyi Target Range

Intentionally vulnerable practice target for Mingyi's red/blue toolbox.
Fake data only, binds `127.0.0.1:18080`, never expose publicly.

Seeded issues for tool practice:
- Reflected XSS: `/search?q=`
- SQL injection (in-memory fake DB): `/item?id=`
- IDOR: `/user?id=`
- Weak demo login: `/login` (fake account)
- Unauthenticated `/admin`, directory listing `/backup/`, revealing `robots.txt`
- Missing security headers, verbose server banner

Run: `python3 app.py` then test from the same host / SSH tunnel only.
