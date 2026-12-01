import time
from functools import lru_cache
from fastapi import Depends, FastAPI, HTTPException
from pydantic import BaseModel
from database.db import get_connection, get_response_times, get_top_drugs, get_verdict_counts, insert_claim_check, search_chunks, search_drugs, search_labels
from providers.embeddings import EmbeddingProvider, FastEmbedProvider
from providers.llm import GroqProvider, LLMProvider
from services.checker import check_claim
from groq import RateLimitError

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
    # groq free tier has a limit
    try:
        result = check_claim(request.claim, chunks, llm)
    except RateLimitError:
        raise HTTPException(status_code=429, detail="Busy, try again in a minute.")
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
    result["section"] = None
    for chunk in chunks:
        if chunk[0] == result.get("chunk_id"):
            result["section"] = chunk[1]
    return result

@app.get("/api/stats")
def stats(conn=Depends(get_db)):
    cursor = conn.cursor()
    verdicts = []
    for row in get_verdict_counts(cursor):
        verdicts.append({"verdict": row[0], "count": row[1]})

    top_drugs = []
    for row in get_top_drugs(cursor):
        top_drugs.append({"brand_name": row[0], "count": row[1]})

    times = get_response_times(cursor)
    return {
        "total_checks": times[0],
        "avg_ms": times[1],
        "p50_ms": times[2],
        "p95_ms": times[3],
        "verdicts": verdicts,
        "top_drugs": top_drugs,
    }

@app.get("/api/search")
def search(text: str, conn=Depends(get_db)):
    if text.strip() == "":
        return []
    
    rows = search_labels(conn.cursor(), text)
    results = []
    for row in rows:
        results.append({"brand_name": row[0], "section_name": row[1], "snippet": row[2]})
    return results