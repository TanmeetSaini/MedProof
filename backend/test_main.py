from fastapi.testclient import TestClient
from main import app, get_db, get_embedder, get_llm
from providers.embeddings import FakeEmbeddingProvider
from providers.llm import FakeLLMProvider

client = TestClient(app)

def fake_db():
    return None
app.dependency_overrides[get_db] = fake_db
app.dependency_overrides[get_llm] = FakeLLMProvider
app.dependency_overrides[get_embedder] = FakeEmbeddingProvider

def test_health():
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}

def test_empty_claim():
    response = client.post("/api/check", json={"drug_id": 1, "claim": "   "})
    assert response.status_code == 400

def test_too_long_claim():
    response = client.post("/api/check", json={"drug_id": 1, "claim": "a" * 501})
    assert response.status_code == 400