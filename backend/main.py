from fastapi import Depends, FastAPI
from pydantic import BaseModel
from providers.llm import GroqProvider, LLMProvider

app = FastAPI(title="MedProof API")

class ClaimRequest(BaseModel):
    claim: str

def get_llm():
    return GroqProvider()

@app.get("/api/health")
def health():
    return {"status": "ok"}

@app.post("/api/check")
def check(request: ClaimRequest, llm: LLMProvider = Depends(get_llm)):
    answer = llm.ask(request.claim)
    return {"claim": request.claim, "answer": answer}