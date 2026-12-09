"""LinkSnap: full-stack URL shortener (Flask API + SQLite + single-page frontend).

Shorten a link to a 6-character code, redirect through it, count clicks and show
per-link stats. Synthetic demo only, no accounts. AI-assisted practice project.
"""
import os
import re
import secrets
import sqlite3
from flask import Flask, g, jsonify, redirect, request, Response
from page import PAGE

URL_RE = re.compile(r"^https?://[^\s/]+\.[^\s]+$", re.I)
CODE_RE = re.compile(r"^[0-9a-zA-Z]{6}$")


def create_app(db_path=None):
    app = Flask(__name__)
    app.config["DB_PATH"] = db_path or os.environ.get("LINKSNAP_DB", "/tmp/linksnap.db")

    def db():
        if "db" not in g:
            g.db = sqlite3.connect(app.config["DB_PATH"])
            g.db.row_factory = sqlite3.Row
            g.db.executescript(
                "CREATE TABLE IF NOT EXISTS links(code TEXT PRIMARY KEY, url TEXT NOT NULL, hits INTEGER NOT NULL DEFAULT 0, created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);"
                "CREATE TABLE IF NOT EXISTS clicks(id INTEGER PRIMARY KEY, code TEXT NOT NULL, referrer TEXT);")
        return g.db

    @app.teardown_appcontext
    def close(_e):
        c = g.pop("db", None)
        if c is not None:
            c.close()

    def err(m, code=400):
        return jsonify({"error": m}), code

    def view(row):
        return {"code": row["code"], "url": row["url"], "hits": row["hits"], "created_at": row["created_at"]}

    @app.get("/")
    def index():
        return Response(PAGE, mimetype="text/html")

    @app.get("/api/health")
    def health():
        return jsonify({"status": "ok", "service": "linksnap"})

    @app.get("/api/links")
    def list_links():
        return jsonify([view(r) for r in db().execute("SELECT * FROM links ORDER BY created_at DESC, code")])

    @app.post("/api/links")
    def create_link():
        d = request.get_json(silent=True) or {}
        url = str(d.get("url", "")).strip()
        if not URL_RE.match(url):
            return err("a full http(s) URL is required")
        if len(url) > 500:
            return err("URL too long (max 500 chars)")
        code = str(d.get("code", "")).strip()
        if code and not CODE_RE.match(code):
            return err("custom code must be 6 letters or digits")
        for _ in range(5):
            candidate = code or secrets.token_urlsafe(5)[:6].replace("-", "a").replace("_", "b")
            try:
                db().execute("INSERT INTO links(code,url) VALUES (?,?)", (candidate, url))
                db().commit()
                return jsonify(view(db().execute("SELECT * FROM links WHERE code=?", (candidate,)).fetchone())), 201
            except sqlite3.IntegrityError:
                if code:
                    return err("that code is taken", 409)
        return err("could not allocate a code", 500)

    @app.get("/api/links/<code>")
    def link_stats(code):
        row = db().execute("SELECT * FROM links WHERE code=?", (code,)).fetchone()
        if not row:
            return err("not found", 404)
        out = view(row)
        out["recent_clicks"] = [r["referrer"] for r in db().execute(
            "SELECT referrer FROM clicks WHERE code=? ORDER BY id DESC LIMIT 5", (code,))]
        return jsonify(out)

    @app.get("/<code>")
    def follow(code):
        row = db().execute("SELECT url FROM links WHERE code=?", (code,)).fetchone()
        if not row:
            return err("unknown link", 404)
        db().execute("INSERT INTO clicks(code,referrer) VALUES (?,?)", (code, (request.referrer or "direct")[:200]))
        db().execute("UPDATE links SET hits = hits + 1 WHERE code=?", (code,))
        db().commit()
        return redirect(row["url"], code=302)

    @app.delete("/api/links/<code>")
    def delete_link(code):
        db().execute("DELETE FROM clicks WHERE code=?", (code,))
        cur = db().execute("DELETE FROM links WHERE code=?", (code,))
        db().commit()
        return (jsonify({"deleted": code}) if cur.rowcount else err("not found", 404))

    return app


app = create_app()

if __name__ == "__main__":
    app.run()
