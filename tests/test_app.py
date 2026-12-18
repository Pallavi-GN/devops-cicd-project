import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "app"))

from main import app  # noqa: E402


def client():
    app.config["TESTING"] = True
    return app.test_client()


def test_health():
    r = client().get("/health")
    assert r.status_code == 200
    assert r.get_json() == {"status": "ok"}


def test_create_and_list_items():
    c = client()
    r = c.post("/items", json={"name": "demo"})
    assert r.status_code == 201
    assert "demo" in str(c.get("/items").get_json())


def test_create_item_validation():
    assert client().post("/items", json={}).status_code == 400


def test_metrics_exposed():
    client().get("/health")
    body = client().get("/metrics").get_data(as_text=True)
    assert "app_requests_total" in body
