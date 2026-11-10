from fastapi import FastAPI

app = FastAPI(title="MedProof API")


@app.get("/api/health")
def health():
    return {"status": "ok"}