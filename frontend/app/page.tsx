"use client";
import { useState } from "react";

type Drug = {
  drug_id: number;
  brand_name: string;
  generic_name: string;
};

export default function Home() {
  const [search, setSearch] = useState("");
  const [drugs, setDrugs] = useState<Drug[]>([]);
  const [selectedDrug, setSelectedDrug] = useState<Drug | null>(null);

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

  return (
    <main className="container">
      <h1>MedProof</h1>
      <p className="subtitle">
        Check drug marketing claims against the official FDA label, with the
        exact quote as proof.
      </p>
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
        {selectedDrug !== null && (
          <p>Selected: {selectedDrug.brand_name}</p>
        )}
      </div>
    </main>
  );
}