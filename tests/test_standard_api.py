from fastapi.testclient import TestClient
from api.server import app

client = TestClient(app)


def test_health():
    assert client.get("/health").json()["service"] == "usgs-npwgd"


def test_openapi():
    assert client.get("/openapi.json").status_code == 200
