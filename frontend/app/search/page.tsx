"use client";
import { useState } from "react";

type Result = {
  brand_name: string;
  section_name: string;
  snippet: string;
};

// highlight the words marked with @@ by the backend
function highlight(snippet: string) {
  const pieces = snippet.split("@@");
  const parts = [];

  for (let i = 0; i < pieces.length; i++) {
    if (i % 2 === 1) {
      parts.push(<mark key={i}>{pieces[i]}</mark>);
    } else {
      parts.push(<span key={i}>{pieces[i]}</span>);
    }
  }

  return parts;
}

export default function SearchPage() {
  const [text, setText] = useState("");
  const [results, setResults] = useState<Result[]>([]);
  const [searched, setSearched] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function searchLabels() {
    setLoading(true);
    setError("");

    try {
      const response = await fetch("/api/search?text=" + encodeURIComponent(text));
      if (!response.ok) {
        setError("Something went wrong. Try again.");
      } else {
        const data = await response.json();
        setResults(data);
        setSearched(true);
      }
    } catch {
      setError("Could not reach the server.");
    }
    setLoading(false);
  }

  // search when the button is clicked or Enter is pressed
  function handleSubmit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    searchLabels();
  }

  const canSearch = text.trim() !== "" && !loading;

  let buttonText = "Search";
  if (loading) {
    buttonText = "Searching...";
  }

  return (
    <main className="container">
      <h1>Label Search</h1>
      <p className="subtitle">
        Find which drugs mention something in their FDA label.
      </p>
      <a href="/">Back to checker</a>
      <form className="panel" onSubmit={handleSubmit}>
        <label htmlFor="search-text">Search all labels</label>
        <input
          id="search-text"
          type="text"
          placeholder="suicidal thoughts, liver damage, pregnancy..."
          value={text}
          onChange={(event) => setText(event.target.value)}
        />
        <button type="submit" disabled={!canSearch}>
          {buttonText}
        </button>
        {error !== "" && <p className="error">{error}</p>}
      </form>
      {searched && results.length === 0 && (
        <p>No labels mention that.</p>
      )}
      {results.map((result) => (
        <div className="panel" key={result.brand_name}>
          <h2>{result.brand_name}</h2>
          <p className="source">From: {result.section_name.replaceAll("_", " ")}</p>
          <p>{highlight(result.snippet)}</p>
        </div>
      ))}
    </main>
  );
}