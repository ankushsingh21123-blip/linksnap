import pytest
from app import create_app


@pytest.fixture
def c(tmp_path):
    return create_app(str(tmp_path / "t.db")).test_client()


def mk(c, url="https://example.com/a", code=""):
    return c.post("/api/links", json={"url": url, "code": code})


def test_health_and_page(c):
    assert c.get("/api/health").json["service"] == "linksnap"
    assert b"LinkSnap" in c.get("/").data


def test_create_returns_six_char_code(c):
    r = mk(c)
    assert r.status_code == 201 and len(r.json["code"]) == 6 and r.json["hits"] == 0


def test_url_validation(c):
    assert mk(c, "not a url").status_code == 400
    assert mk(c, "ftp://example.com").status_code == 400
    assert mk(c, "https://" + "a" * 600).status_code == 400


def test_custom_code_and_conflict(c):
    assert mk(c, code="promo1").json["code"] == "promo1"
    assert mk(c, code="promo1").status_code == 409
    assert mk(c, code="toolong7").status_code == 400


def test_redirect_counts_clicks(c):
    code = mk(c).json["code"]
    r = c.get("/" + code)
    assert r.status_code == 302 and r.headers["Location"] == "https://example.com/a"
    c.get("/" + code, headers={"Referer": "https://news.example/post"})
    stats = c.get(f"/api/links/{code}").json
    assert stats["hits"] == 2 and stats["recent_clicks"][0] == "https://news.example/post"


def test_unknown_code(c):
    assert c.get("/zzzzzz").status_code == 404
    assert c.get("/api/links/zzzzzz").status_code == 404


def test_list_and_delete(c):
    code = mk(c).json["code"]
    assert any(x["code"] == code for x in c.get("/api/links").json)
    assert c.delete(f"/api/links/{code}").status_code == 200
    assert c.get(f"/api/links/{code}").status_code == 404
    assert c.delete(f"/api/links/{code}").status_code == 404
