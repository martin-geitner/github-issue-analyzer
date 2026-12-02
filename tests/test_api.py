from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_analyze_success(monkeypatch):
    def mock_analyze_issue(text):
        return {
            "category": "bug",
            "priority": "high",
            "summary": "App crashes on upload",
            "confidence": 0.95,
        }

    monkeypatch.setattr("app.llm.analyze_issue", mock_analyze_issue)

    response = client.post(
        "/analyze", json={"text": "App crashes when uploading a file"}
    )

    assert response.status_code == 200

    data = response.json()
    assert data["category"] == "bug"
    assert data["priority"] == "high"
    assert isinstance(data["confidence"], float)


def test_input_validation():
    response = client.post("/analyze", json={"text": "short"})

    assert response.status_code == 422


def test_llm_failure(monkeypatch):

    def mock_analyze_issue(text):
        raise ValueError("Invalid JSON")

    monkeypatch.setattr("app.main.analyze_issue", mock_analyze_issue)

    response = client.post("/analyze", json={"text": "App crashes randomly"})

    assert response.status_code == 422
    assert "Invalid JSON" in response.json()["detail"]


def test_llm_unavailable(monkeypatch):
    def mock_analyze_issue(text):
        raise ConnectionError("Cannot connect")

    monkeypatch.setattr("app.main.analyze_issue", mock_analyze_issue)

    response = client.post("/analyze", json={"text": "App crashes"})

    assert response.status_code == 503
    assert "LLM service unavailable" in response.json()["detail"]
