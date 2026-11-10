from fastapi.testclient import TestClient
from main import app, get_llm
from providers.llm import FakeLLMProvider

client = TestClient(app)

def get_fake_llm():
    return FakeLLMProvider(answer="fake answer")

def test_health():
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}

def test_check():
    app.dependency_overrides[get_llm] = get_fake_llm
    try:
        response = client.post("/api/check", json={"claim": "Advil is safe for kids"})
        assert response.status_code == 200
        assert response.json() == {
            "claim": "Advil is safe for kids",
            "answer": "fake answer",
        }
    finally:
        app.dependency_overrides.clear()