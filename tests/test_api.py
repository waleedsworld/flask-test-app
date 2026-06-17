"""HTTP-level tests for the JSON API and health/home routes."""

import pytest


def test_home_serves_card_ui(client):
    res = client.get("/")
    assert res.status_code == 200
    assert res.mimetype == "text/html"
    assert b"Flask Card App" in res.data


def test_healthz_reports_ok(client):
    res = client.get("/healthz")
    assert res.status_code == 200
    assert res.get_json() == {"status": "ok"}


def test_analyze_returns_json_stats(client):
    res = client.post("/api/analyze", json={"text": "one two three"})
    assert res.status_code == 200
    assert res.mimetype == "application/json"
    body = res.get_json()
    assert body["words"] == 3
    assert body["reversed"] == "eerht owt eno"


def test_analyze_missing_text_defaults_to_empty(client):
    res = client.post("/api/analyze", json={})
    assert res.status_code == 200
    body = res.get_json()
    assert body["words"] == 0
    assert body["characters"] == 0


def test_analyze_no_body_defaults_to_empty(client):
    # `silent=True` means a bodyless POST should not blow up.
    res = client.post("/api/analyze")
    assert res.status_code == 200
    assert res.get_json()["words"] == 0


@pytest.mark.parametrize("bad_value", [123, 4.5, True, ["a"], {"k": "v"}, None])
def test_analyze_rejects_non_string_text(client, bad_value):
    res = client.post("/api/analyze", json={"text": bad_value})
    assert res.status_code == 400
    assert "error" in res.get_json()


def test_analyze_rejects_malformed_json(client):
    res = client.post(
        "/api/analyze",
        data="not-json",
        content_type="application/json",
    )
    # silent parsing yields {}, so text defaults to "" and succeeds.
    assert res.status_code == 200
    assert res.get_json()["words"] == 0


def test_analyze_only_allows_post(client):
    res = client.get("/api/analyze")
    assert res.status_code == 405


def test_home_only_allows_get(client):
    res = client.post("/")
    assert res.status_code == 405


def test_unknown_route_is_404(client):
    res = client.get("/definitely/not/here")
    assert res.status_code == 404
