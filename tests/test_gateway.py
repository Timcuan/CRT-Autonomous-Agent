from fastapi.testclient import TestClient
from services.api.main import app


def test_healthz_ok():
    client = TestClient(app)
    res = client.get("/healthz")
    assert res.status_code == 200
    assert res.json()["status"] == "ok"
