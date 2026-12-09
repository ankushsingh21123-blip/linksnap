# LinkSnap

Full-stack URL shortener: Flask API + SQLite + single-page frontend. Shorten a link to a 6-character code (custom codes allowed), redirect through it, count clicks per link and show the last referrers.

AI-assisted practice project with synthetic data only. Built for a web development internship application.

API: `GET /api/health`, `GET/POST /api/links`, `GET/DELETE /api/links/<code>`, `GET /<code>` redirects and counts a click.

Run tests: `pip install flask pytest && pytest -q` (7 tests).
