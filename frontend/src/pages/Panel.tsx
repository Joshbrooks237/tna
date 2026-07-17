import { useEffect, useState } from "react";
import { api, Agent, Analysis } from "../api";
import { renderMarkdown } from "../markdown";

export default function Panel() {
  const [agents, setAgents] = useState<Agent[]>([]);
  const [analyses, setAnalyses] = useState<Analysis[]>([]);
  const [busy, setBusy] = useState<string>("");
  const [aiConfigured, setAiConfigured] = useState<boolean>(false);

  const load = () => api.analyses().then(setAnalyses).catch(() => {});
  useEffect(() => {
    api.agents().then(setAgents).catch(() => {});
    api.health().then((h) => setAiConfigured(h.ai_configured)).catch(() => {});
    load();
  }, []);

  async function run(key: string) {
    setBusy(key);
    try { await api.runAgent(key); await load(); } finally { setBusy(""); }
  }
  async function runAll() {
    setBusy("all");
    try { await api.runAll(); await load(); } finally { setBusy(""); }
  }
  async function redTeam() {
    setBusy("red");
    try { await api.redTeam(); await load(); } finally { setBusy(""); }
  }
  async function remove(id: number) {
    await api.deleteAnalysis(id);
    load();
  }

  return (
    <div>
      <h1 className="page-title">Multi-Perspective Panel</h1>
      <p className="page-desc">
        Six perspectives review your case file so you can see it from many angles and
        avoid tunnel vision. None of them is a lawyer or guarantees an outcome.
      </p>

      <div className="banner">
        {aiConfigured ? (
          <>An AI model is configured. Analyses use your case facts, timeline, and legal
          references as context.</>
        ) : (
          <><strong>No AI model configured.</strong> The panel still works: each perspective
          produces a structured, evidence-based worksheet built from your case file. To enable
          written narrative analysis, set <code>OPENAI_API_KEY</code> or
          <code> ANTHROPIC_API_KEY</code> before starting the backend.</>
        )}
      </div>

      <div className="row" style={{ marginBottom: 18 }}>
        <button className="btn" onClick={runAll} disabled={!!busy}>
          {busy === "all" ? <span className="spinner" /> : null} Run all perspectives
        </button>
        <button className="btn warn" onClick={redTeam} disabled={!!busy}>
          {busy === "red" ? <span className="spinner" /> : null} Challenge This Analysis (Red Team)
        </button>
      </div>

      <div className="section">
        <div className="agent-grid">
          {agents.map((a) => (
            <div className="card agent-card" key={a.key}>
              <h3>{a.name}</h3>
              <div className="role">{a.role}</div>
              <ul>{a.focus.map((f, i) => <li key={i}>{f}</li>)}</ul>
              <button className="btn secondary small" onClick={() => run(a.key)} disabled={!!busy}>
                {busy === a.key ? <span className="spinner" /> : null} Run this perspective
              </button>
            </div>
          ))}
        </div>
      </div>

      <div className="section">
        <h2>Analyses ({analyses.length})</h2>
        {analyses.length === 0 && <div className="card empty">No analyses yet. Run a perspective above.</div>}
        {analyses.map((a) => (
          <div className={"analysis" + (a.is_red_team ? " red" : "")} key={a.id}>
            <div className="row spread">
              <strong>{a.agent_name}</strong>
              <span className="row">
                <span className="muted small">{a.model_used === "offline" ? "worksheet" : a.model_used} · {a.created_at}</span>
                <button className="btn danger small" onClick={() => remove(a.id)}>Delete</button>
              </span>
            </div>
            <div className="analysis-body" dangerouslySetInnerHTML={{ __html: renderMarkdown(a.content) }} />
          </div>
        ))}
      </div>
    </div>
  );
}
