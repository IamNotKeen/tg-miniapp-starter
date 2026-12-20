from fastapi.testclient import TestClient

from app.main import app
from conftest import make_init_data

c = TestClient(app)
H = {"Authorization": "tma " + make_init_data()}


def test_requires_telegram():
    assert c.get("/api/me").status_code == 401
    assert c.get("/api/me", headers={"Authorization": "tma hash=x"}).status_code == 401
    assert c.get("/api/me", headers=H).json()["first_name"] == "Aziz"


def test_order_uses_server_prices():
    r = c.post("/api/orders", json={"items": {"plov": 2, "choy": 1, "fake": 5}, "comment": "no onions"}, headers=H)
    assert r.status_code == 200
    assert r.json()["total"] == 2 * 45000 + 9000 and "fake" not in r.json()["items"]
    assert c.post("/api/orders", json={"items": {"fake": 1}}, headers=H).status_code == 400
    assert c.get("/api/orders", headers=H).json()["items"][0]["total"] == 99000
    other = {"Authorization": "tma " + make_init_data(user_id=7)}
    assert c.get("/api/orders", headers=other).json()["items"] == []


def test_catalog_and_health():
    assert c.get("/api/health").json() == {"ok": True}
    assert len(c.get("/api/catalog").json()["items"]) == 6
