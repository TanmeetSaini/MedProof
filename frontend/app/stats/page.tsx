"use client";
import { useEffect, useState } from "react";

type Stats = {
  total_checks: number;
  avg_ms: number | null;
  p50_ms: number | null;
  p95_ms: number | null;
  verdicts: { verdict: string; count: number }[];
  top_drugs: { brand_name: string; count: number }[];
};

export default function StatsPage() {
  const [stats, setStats] = useState<Stats | null>(null);
  const [error, setError] = useState("");

  async function loadStats() {
    try {
      const response = await fetch("/api/stats");
      const data = await response.json();
      setStats(data);
    } catch {
      setError("Could not load stats.");
    }
  }

  useEffect(() => {
    loadStats();
  }, []);

  return (
    <main className="container">
      <h1>Stats</h1>
      <p className="subtitle">Every claim checked on MedProof, counted with SQL.</p>
      <a href="/">Back to checker</a>
      {error !== "" && <p className="error">{error}</p>}
      {stats === null && error === "" && <p>Loading...</p>}

      {stats !== null && (
        <div>
          <div className="panel">
            <h2>Response time</h2>
            <p>Total checks: {stats.total_checks}</p>
            <p>Average: {stats.avg_ms ?? "-"} ms</p>
            <p>Median (p50): {stats.p50_ms ?? "-"} ms</p>
            <p>p95: {stats.p95_ms ?? "-"} ms</p>
          </div>

          <div className="panel">
            <h2>Verdicts</h2>
            {stats.verdicts.map((row) => (
              <p key={row.verdict}>
                {row.verdict}: {row.count}
              </p>
            ))}
          </div>

          <div className="panel">
            <h2>Most checked drugs</h2>
            {stats.top_drugs.map((row) => (
              <p key={row.brand_name}>
                {row.brand_name}: {row.count}
              </p>
            ))}
          </div>
        </div>
      )}
    </main>
  );
}