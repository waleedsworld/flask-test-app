"""A small but honest test suite for the Flask Card App."""

import app as flask_app


def test_analyze_counts():
    result = flask_app.analyze("Hello world. Flask rocks!")
    assert result["words"] == 4
    assert result["sentences"] == 2
    assert result["characters"] == len("Hello world. Flask rocks!")
    assert result["reversed"] == "!skcor ksalF .dlrow olleH"


def test_analyze_empty():
    result = flask_app.analyze("")
    assert result["words"] == 0
    assert result["sentences"] == 0
    assert result["reading_seconds"] == 0


def test_home_route():
    client = flask_app.app.test_client()
    res = client.get("/")
    assert res.status_code == 200
    assert b"Flask Card App" in res.data


def test_api_analyze():
    client = flask_app.app.test_client()
    res = client.post("/api/analyze", json={"text": "one two three"})
    assert res.status_code == 200
    assert res.get_json()["words"] == 3


def test_api_rejects_non_string():
    client = flask_app.app.test_client()
    res = client.post("/api/analyze", json={"text": 123})
    assert res.status_code == 400


def test_healthz():
    client = flask_app.app.test_client()
    res = client.get("/healthz")
    assert res.status_code == 200
    assert res.get_json()["status"] == "ok"


def test_home_has_seo_tags():
    client = flask_app.app.test_client()
    res = client.get("/")
    assert b'property="og:title"' in res.data
    assert b'rel="canonical"' in res.data


def test_robots_txt():
    client = flask_app.app.test_client()
    res = client.get("/robots.txt")
    assert res.status_code == 200
    assert res.mimetype == "text/plain"
    assert b"Sitemap:" in res.data


def test_sitemap_xml():
    client = flask_app.app.test_client()
    res = client.get("/sitemap.xml")
    assert res.status_code == 200
    assert res.mimetype == "application/xml"
    assert b"<urlset" in res.data


def test_security_headers_present():
    client = flask_app.app.test_client()
    res = client.get("/")
    assert res.headers["X-Content-Type-Options"] == "nosniff"
    assert "Cache-Control" in res.headers
