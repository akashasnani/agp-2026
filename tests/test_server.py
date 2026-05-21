from fastapi.testclient import TestClient
from app.server import app

def test_http_endpoint():
    client = TestClient(app)
    res = client.get("/api/match-status")
    assert res.status_code == 200
    assert "live_score" in res.json()
    assert "prediction_history" in res.json()
