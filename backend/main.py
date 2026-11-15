import time
from functools import lru_cache
from fastapi import Depends, FastAPI
from pydantic import BaseModel
from database.db import get_connection, insert_claim_check, search_chunks, search_drugs
from providers.embeddings import EmbeddingProvider, FastEmbedProvider
from providers.llm import GroqProvider, LLMProvider
from services.checker import check_claim

app = FastAPI(title="MedProof API")

class ClaimRequest(BaseModel):
    drug_id: int
    claim: str

def get_llm():
    return GroqProvider()

@lru_cache
def get_embedder():
    return FastEmbedProvider()

def get_db():
    conn = get_connection()
    try:
        yield conn
    finally:
        conn.close()

@app.get("/api/health")
def health():
    return {"status": "ok"}

@app.get("/api/drugs")
def drugs(name: str, conn=Depends(get_db)):
    rows = search_drugs(conn.cursor(), name)
    results = []
    for row in rows:
        results.append({"drug_id": row[0], "brand_name": row[1], "generic_name": row[2]})
    return results

@app.post("/api/check")
def check(
    request: ClaimRequest,
    llm: LLMProvider = Depends(get_llm),
    embedder: EmbeddingProvider = Depends(get_embedder),
    conn=Depends(get_db),
):
    start = time.perf_counter()
    embedding = embedder.embed(request.claim)
    chunks = search_chunks(conn.cursor(), request.drug_id, embedding)
    result = check_claim(request.claim, chunks, llm)
    response_time_ms = int((time.perf_counter() - start) * 1000)

    insert_claim_check(
        conn.cursor(),
        request.drug_id,
        request.claim,
        result["verdict"],
        result.get("chunk_id"),
        result.get("quote"),
        result.get("explanation", ""),
        response_time_ms,
    )
    conn.commit()

    result["claim"] = request.claim
    result["response_time_ms"] = response_time_ms
    return result