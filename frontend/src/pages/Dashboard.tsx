import { useEffect, useState } from "react";
import { api, Summary, TimelineEvent, Fact, ActionItem } from "../api";

export default function Dashboard() {
  const [summary, setSummary] = useState<Summary | null>(null);
  const [meta, setMeta] = useState<Record<string, string>>({});
  const [timeline, setTimeline] = useState<TimelineEvent[]>([]);
  const [facts, setFacts] = useState<Fact[]>([]);
  const [actions, setActions] = useState<ActionItem[]>([]);

  useEffect(() => {
    api.summary().then(setSummary).catch(() => {});
    api.caseMeta().then(setMeta).catch(() => {});
    api.timeline().then(setTimeline).catch(() => {});
    api.facts().then(setFacts).catch(() => {});
    api.actions().then(setActions).catch(() => {});
  }, []);

  const confirmed = timeline.filter((t) => t.status === "confirmed");
  const unknowns = timeline.filter((t) => t.status === "unknown");
  const needVerify = facts.filter((f) => f.needs_verification);
  const nextActions = actions.filter((a) => a.status !== "done").slice(0, 5);

  return (
    <div>
      <h1 className="page-title">Case Dashboard</h1>
      <p className="page-desc">A calm, organized overview of your housing case.</p>

      <div className="banner">
        <strong>This tool is not a lawyer and does not give legal advice.</strong> It helps
        you organize documents, timelines, and research so you can prepare for a
        conversation with a qualified California housing attorney.
      </div>

      <div className="section">
        <div className="grid">
          <Stat num={summary?.documents} label="Documents" />
          <Stat num={summary?.facts_need_verification} label="Facts to verify" />
          <Stat num={summary?.unknowns} label="Unknowns" />
          <Stat num={summary?.open_actions} label="Open actions" />
          <Stat num={summary?.analyses} label="Analyses run" />
          <Stat num={summary?.legal_entries} label="Legal references" />
        </div>
      </div>

      <div className="section">
        <div className="card">
          <h2 style={{ marginTop: 0 }}>{meta.case_title || "Your case"}</h2>
          <p className="small"><strong>Location:</strong> {meta.location}</p>
          <p className="small"><strong>Length of tenancy:</strong> {meta.tenancy_length}</p>
          <p className="small"><strong>Situation:</strong> {meta.situation}</p>
          <p className="small"><strong>Goal:</strong> {meta.goal}</p>
        </div>
      </div>

      <div className="section">
        <h2>Where things stand</h2>
        <div className="status-cols">
          <div className="status-col known">
            <h3>Known</h3>
            <ul>
              {confirmed.length === 0 && <li className="muted">Nothing confirmed yet.</li>}
              {confirmed.slice(0, 6).map((t) => (
                <li key={t.id}>{t.event_date ? `${t.event_date}: ` : ""}{t.event}</li>
              ))}
            </ul>
          </div>
          <div className="status-col unknown">
            <h3>Unknown</h3>
            <ul>
              {unknowns.length === 0 && <li className="muted">No open unknowns logged.</li>}
              {unknowns.slice(0, 6).map((t) => (
                <li key={t.id}>{t.event}</li>
              ))}
            </ul>
          </div>
          <div className="status-col action">
            <h3>Action Needed</h3>
            <ul>
              {nextActions.length === 0 && <li className="muted">Checklist is clear.</li>}
              {nextActions.map((a) => (
                <li key={a.id}>{a.title}</li>
              ))}
              {needVerify.length > 0 && (
                <li>Verify {needVerify.length} extracted fact(s) on the Facts page.</li>
              )}
            </ul>
          </div>
          <div className="status-col waiting">
            <h3>Waiting For</h3>
            <ul>
              {actions.filter((a) => a.status === "waiting").slice(0, 4).map((a) => (
                <li key={a.id}>{a.title}</li>
              ))}
              <li>Attorney consultation.</li>
              <li>Clarity on ownership / probate status.</li>
            </ul>
          </div>
        </div>
      </div>

      <div className="section">
        <h2>Suggested first moves</h2>
        <div className="card">
          <ol className="small" style={{ margin: 0, paddingLeft: 18 }}>
            <li>Upload the termination notice, lease, and any rent-increase notices (Documents).</li>
            <li>Confirm or discard extracted facts (Facts).</li>
            <li>Fill in exact dates on the Timeline.</li>
            <li>Work through the Actions checklist — gather, verify, logistics.</li>
            <li>Run the Perspective Panel, then Challenge This Analysis.</li>
            <li>Export a Lawyer Packet before your attorney meeting.</li>
          </ol>
        </div>
      </div>
    </div>
  );
}

function Stat({ num, label }: { num?: number; label: string }) {
  return (
    <div className="card stat">
      <div className="num">{num ?? "—"}</div>
      <div className="label">{label}</div>
    </div>
  );
}
