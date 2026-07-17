import { useState } from "react";
import { api, SearchResults } from "../api";

export default function Search() {
  const [q, setQ] = useState("");
  const [results, setResults] = useState<SearchResults | null>(null);
  const [busy, setBusy] = useState(false);

  async function run(query?: string) {
    const term = (query ?? q).trim();
    if (!term) {
      setResults(null);
      return;
    }
    setBusy(true);
    try {
      const r = await api.search(term);
      setResults(r);
    } finally {
      setBusy(false);
    }
  }

  const total = results
    ? results.documents.length + results.facts.length + results.timeline.length
      + results.legal.length + (results.actions?.length || 0)
    : 0;

  return (
    <div>
      <h1 className="page-title">Search</h1>
      <p className="page-desc">
        Search across documents, extracted facts, the timeline, legal research, and your checklist.
      </p>

      <div className="row" style={{ marginBottom: 18 }}>
        <input
          style={{ flex: 1 }}
          value={q}
          placeholder="e.g. exemption, 60 day, deceased, relocation, POD…"
          onChange={(e) => setQ(e.target.value)}
          onKeyDown={(e) => { if (e.key === "Enter") run(); }}
        />
        <button className="btn" onClick={() => run()} disabled={busy || !q.trim()}>
          {busy ? <span className="spinner" /> : null} Search
        </button>
      </div>

      <div className="row" style={{ marginBottom: 18 }}>
        {["AB 1482", "exemption", "relocation", "deceased", "60 day", "ownership", "service"].map((s) => (
          <button key={s} className="btn secondary small" onClick={() => { setQ(s); run(s); }}>{s}</button>
        ))}
      </div>

      {!results && <div className="card empty">Type a term and press Search.</div>}
      {results && total === 0 && <div className="card empty">No matches for “{results.query}”.</div>}

      {results && total > 0 && (
        <>
          <p className="small muted" style={{ marginBottom: 16 }}>{total} match(es) for “{results.query}”</p>

          {results.documents.length > 0 && (
            <div className="section">
              <h2>Documents ({results.documents.length})</h2>
              <table>
                <thead><tr><th>File</th><th>Type</th><th>Added</th></tr></thead>
                <tbody>
                  {results.documents.map((d) => (
                    <tr key={d.id}>
                      <td>{d.filename}</td>
                      <td><span className="pill type">{d.doc_type}</span></td>
                      <td className="small muted">{d.created_at}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}

          {results.facts.length > 0 && (
            <div className="section">
              <h2>Facts ({results.facts.length})</h2>
              <table>
                <thead><tr><th>Category</th><th>Fact</th><th>Confidence</th><th></th></tr></thead>
                <tbody>
                  {results.facts.map((f) => (
                    <tr key={f.id}>
                      <td><span className="pill type">{f.category}</span></td>
                      <td>{f.fact}</td>
                      <td><span className={"pill " + f.confidence}>{f.confidence}</span></td>
                      <td>{f.needs_verification ? <span className="pill verify">verify</span> : null}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}

          {results.timeline.length > 0 && (
            <div className="section">
              <h2>Timeline ({results.timeline.length})</h2>
              <table>
                <thead><tr><th>Date</th><th>Event</th><th>Status</th></tr></thead>
                <tbody>
                  {results.timeline.map((t) => (
                    <tr key={t.id}>
                      <td>{t.event_date || "undated"}</td>
                      <td>{t.event}</td>
                      <td><span className={"pill " + t.status}>{t.status}</span></td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}

          {results.legal.length > 0 && (
            <div className="section">
              <h2>Legal research ({results.legal.length})</h2>
              {results.legal.map((l) => (
                <div className="card legal-entry" key={l.id}>
                  <h3>{l.title}</h3>
                  <div className="cite">{l.citation}</div>
                  <div className="small">{l.relevance}</div>
                </div>
              ))}
            </div>
          )}

          {results.actions && results.actions.length > 0 && (
            <div className="section">
              <h2>Actions ({results.actions.length})</h2>
              {results.actions.map((a) => (
                <div className="card" key={a.id} style={{ marginBottom: 10 }}>
                  <div className="row">
                    <span className="pill type">{a.category}</span>
                    <span className="pill medium">{a.status}</span>
                  </div>
                  <div style={{ fontWeight: 600, marginTop: 6 }}>{a.title}</div>
                  {a.notes && <div className="small muted">{a.notes}</div>}
                </div>
              ))}
            </div>
          )}
        </>
      )}
    </div>
  );
}
