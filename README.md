# MedProof

MedProof uses retrieval-augmented generation (RAG) to check drug claims against FDA labels and provides verdicts with verified citations as evidence.

**Live site:** [https://medproof-six.vercel.app](https://medproof-six.vercel.app)

## Features

- Check claims against FDA labels for 100 common drugs.
- Receive a verdict: Supported, Contradicted, or Not enough label evidence.
- View exact quotes from FDA labels as citations.
- Search across all drug labels using keyword and semantic search.

*This is not medical advice.*

## How It Works

1. Drug labels are collected from the openFDA API, split into chunks, and stored with embeddings in PostgreSQL using pgvector.
2. The five most relevant chunks from the selected drug's label are retrieved.
3. If no chunks meet the similarity threshold, the system returns "Not enough label evidence" without calling the LLM.
4. The LLM generates a verdict and citation using the retrieved text.
5. The citation is checked against the original label before returning the result.

## Evaluation

MedProof was evaluated on 150 claims.

| Dataset | Claims | Accuracy |
|---|---:|---:|
| Development | 40 | 88% → 98% |
| Held-out test | 60 | 97% |
| Real-world claims | 50 | 86% |

Only 2 of the 50 real-world claims received a confidently incorrect verdict.

The claims were manually labeled, and the held-out claims were written using label text. Evaluation covers 60 of the 100 supported drugs.

## Engineering Decisions

- **Modular design:** Separates data retrieval, embeddings, LLM calls, and claim verification.
- **Dependency injection:** Uses interchangeable embedding and LLM providers, making components easier to test and replace.
- **Citation validation:** Checks generated quotes against the original label to prevent fabricated citations.
- **Database indexing:** Tested an HNSW index, but it lowered retrieval accuracy (97/99 → 91/99) because each claim only searches one drug's label. Exact vector search was kept.
- **Hybrid search:** Keyword search alone missed searches like "heart damage", so semantic search was added with a similarity cutoff to keep unrelated results out.
- **Automated testing:** Uses pytest to test backend components and API endpoints, with GitHub Actions to run tests automatically.

## Limitations

- The LLM may use knowledge outside the provided label text.
- API usage is limited by Groq's free tier.

## Tech Stack

- **Frontend:** Next.js, TypeScript
- **Backend:** Python, FastAPI
- **Database:** PostgreSQL (Neon), pgvector
- **AI:** FastEmbed (`bge-small-en-v1.5`), Groq (`gpt-oss-120b`)
- **Testing:** pytest
- **Infrastructure:** Docker, GitHub Actions, Vercel

## Run Locally

Requires Docker, Node.js, and a Groq API key.

1. Create `backend/.env` with `GROQ_API_KEY=your_key_here`.

2. Start the backend and database:

   ```bash
   docker compose up --build
   ```

3. Load the drug labels in a second terminal:

   ```bash
   docker compose exec backend uv run python -m scripts.load_drugs
   ```

4. Start the frontend:

   ```bash
   cd frontend
   npm install
   npm run dev
   ```

5. Open http://localhost:3000.

## Tests

From the `backend/` directory:

```bash
uv run pytest
```
