"use client";
import { useState } from "react";

type Drug = {
  drug_id: number;
  brand_name: string;
  generic_name: string;
};

type CheckResult = {
  verdict: string;
  quote: string | null;
  explanation: string;
  section: string | null;
  response_time_ms: number;
};

function verdictClass(verdict: string) {
  if (verdict === "Supported by label") {
    return "supported";
  }
  if (verdict === "Contradicted by label") {
    return "contradicted";
  }
  return "not-enough";
}

export default function Home() {
  const [search, setSearch] = useState("");
  const [drugs, setDrugs] = useState<Drug[]>([]);
  const [selectedDrug, setSelectedDrug] = useState<Drug | null>(null);
  const [claim, setClaim] = useState("");
  const [result, setResult] = useState<CheckResult | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function searchDrugs(text: string) {
    setSearch(text);
    setSelectedDrug(null);

    if (text.length < 2) {
      setDrugs([]);
      return;
    }
    const response = await fetch("/api/drugs?name=" + encodeURIComponent(text));
    const results = await response.json();
    setDrugs(results);
  }

  function pickDrug(drug: Drug) {
    setSelectedDrug(drug);
    setSearch(drug.brand_name);
    setDrugs([]);
  }

  async function checkClaim() {
    if (selectedDrug === null) {
      return;
    }
    setLoading(true);
    setError("");
    setResult(null);
    try {
      const response = await fetch("/api/check", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ drug_id: selectedDrug.drug_id, claim: claim }),
      });
      if (response.status === 429) {
        setError("MedProof is busy right now. Try again in a minute.");
      } else if (!response.ok) {
        setError("Something went wrong. Try again in a minute.");
      } else {
        const data = await response.json();
        setResult(data);
      }
    } catch {
      setError("Could not reach the server.");
    }

    setLoading(false);
  }

  const canCheck = selectedDrug !== null && claim.trim() !== "" && !loading;

  return (
    <main className="container">
      <h1>MedProof</h1>
      <p className="subtitle">
        Check drug marketing claims against the official FDA label, with the
        exact quote as proof.
      </p>
      <a href="/search">Search labels</a>
      <div className="panel">
        <label htmlFor="drug-search">Drug</label>
        <input
          id="drug-search"
          type="text"
          placeholder="Type a drug name, like Ozempic"
          value={search}
          onChange={(event) => searchDrugs(event.target.value)}
        />
        {drugs.map((drug) => (
          <button
            key={drug.drug_id}
            className="drug-option"
            onClick={() => pickDrug(drug)}
            aria-label={"Pick " + drug.brand_name}
          >
            {drug.brand_name} ({drug.generic_name})
          </button>
        ))}

        <label htmlFor="claim">Claim</label>
        <textarea
          id="claim"
          rows={3}
          placeholder="Ozempic can cause pancreatitis"
          value={claim}
          onChange={(event) => setClaim(event.target.value)}
        />

        <button onClick={checkClaim} disabled={!canCheck}>
          {loading ? "Checking..." : "Check claim"}
        </button>

        {error !== "" && <p className="error">{error}</p>}
      </div>

      {result !== null && (
        <div className="panel" aria-live="polite">
          <h2 className={verdictClass(result.verdict)}>{result.verdict}</h2>

          {result.quote !== null && (
            <div className="quote">
              <p>&quot;{result.quote}&quot;</p>
              {result.section !== null && (
                <p className="source">
                  From: {result.section.replaceAll("_", " ")}
                </p>
              )}
            </div>
          )}

          <p>{result.explanation}</p>
          <p className="source">Checked in {result.response_time_ms} ms</p>
        </div>
      )}
    </main>
  );
}