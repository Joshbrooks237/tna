import { useEffect, useState } from "react";
import { api, LegalEntry } from "../api";

export default function Legal() {
  const [entries, setEntries] = useState<LegalEntry[]>([]);
  const [q, setQ] = useState("");

  useEffect(() => { api.legal().then(setEntries).catch(() => {}); }, []);

  const filtered = entries.filter((e) => {
    const hay = `${e.title} ${e.citation} ${e.category} ${e.summary} ${e.relevance}`.toLowerCase();
    return hay.includes(q.toLowerCase());
  });

  return (
    <div>
      <h1 className="page-title">California Housing Law Research</h1>
      <p className="page-desc">
        Organized research focused on the California Tenant Protection Act of 2019
        (AB 1482) and related Civil Code sections. Each entry shows the statute name,
        section, its relevance to your case, and the remaining uncertainty.
      </p>

      <div className="banner">
        This is research scaffolding, <strong>not legal advice</strong>. Statutes change —
        verify each citation against the official source
        (<a href="https://leginfo.legislature.ca.gov" target="_blank" rel="noreferrer">leginfo.legislature.ca.gov</a>)
        and confirm with a qualified attorney.
      </div>

      <div className="field" style={{ maxWidth: 380 }}>
        <input placeholder="Search statutes, topics, sections…" value={q} onChange={(e) => setQ(e.target.value)} />
      </div>

      {filtered.map((e) => (
        <div className="card legal-entry" key={e.id}>
          <h3>{e.title}</h3>
          <div className="cite">{e.citation} {e.category ? <span className="pill type">{e.category}</span> : null}</div>
          {e.summary && (<><div className="field-label">Summary</div><div className="small">{e.summary}</div></>)}
          {e.relevance && (<><div className="field-label">Relevance to this case</div><div className="small">{e.relevance}</div></>)}
          {e.uncertainty && (<><div className="field-label">Uncertainty</div><div className="small">{e.uncertainty}</div></>)}
          {e.source_url && <div style={{ marginTop: 8 }}><a href={e.source_url} target="_blank" rel="noreferrer">Official source →</a></div>}
        </div>
      ))}
      {filtered.length === 0 && <div className="card empty">No matching entries.</div>}
    </div>
  );
}
