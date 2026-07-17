import { useEffect, useState } from "react";
import { api, TimelineEvent } from "../api";

const STATUSES = ["confirmed", "recollection", "unknown"];
const CONFIDENCES = ["high", "medium", "low"];

export default function Timeline() {
  const [events, setEvents] = useState<TimelineEvent[]>([]);
  const [form, setForm] = useState<Partial<TimelineEvent>>({
    event: "", event_date: "", status: "confirmed", confidence: "medium",
  });

  const load = () => api.timeline().then(setEvents).catch(() => {});
  useEffect(() => { load(); }, []);

  async function add() {
    if (!form.event?.trim()) return;
    await api.createEvent(form);
    setForm({ event: "", event_date: "", status: "confirmed", confidence: "medium" });
    load();
  }

  async function patch(id: number, p: Partial<TimelineEvent>) {
    await api.updateEvent(id, p);
    load();
  }

  async function remove(id: number) {
    await api.deleteEvent(id);
    load();
  }

  const groups = STATUSES.map((s) => ({ status: s, items: events.filter((e) => e.status === s) }));

  return (
    <div>
      <h1 className="page-title">Case Timeline</h1>
      <p className="page-desc">
        Events are grouped into <strong>confirmed facts</strong>, <strong>your
        recollection</strong>, and <strong>unknown</strong>. Dates found in documents are
        added as recollection until you confirm them. Everything is editable.
      </p>

      <div className="card section">
        <h2 style={{ marginTop: 0 }}>Add an event</h2>
        <div className="row">
          <div style={{ width: 150 }}>
            <label>Date</label>
            <input type="date" value={form.event_date || ""} onChange={(e) => setForm({ ...form, event_date: e.target.value })} />
          </div>
          <div style={{ flex: 1, minWidth: 220 }}>
            <label>Event</label>
            <input value={form.event || ""} placeholder="e.g. Received 60-day termination notice" onChange={(e) => setForm({ ...form, event: e.target.value })} />
          </div>
          <div style={{ width: 150 }}>
            <label>Status</label>
            <select value={form.status} onChange={(e) => setForm({ ...form, status: e.target.value })}>
              {STATUSES.map((s) => <option key={s} value={s}>{s}</option>)}
            </select>
          </div>
          <div style={{ width: 130 }}>
            <label>Confidence</label>
            <select value={form.confidence} onChange={(e) => setForm({ ...form, confidence: e.target.value })}>
              {CONFIDENCES.map((s) => <option key={s} value={s}>{s}</option>)}
            </select>
          </div>
          <div style={{ alignSelf: "flex-end" }}>
            <button className="btn" onClick={add}>Add</button>
          </div>
        </div>
      </div>

      {groups.map((g) => (
        <div className="section" key={g.status}>
          <h2 style={{ textTransform: "capitalize" }}>
            {g.status === "recollection" ? "Your recollection" : g.status === "unknown" ? "Unknown / to determine" : "Confirmed facts"}
            {" "}<span className="muted small">({g.items.length})</span>
          </h2>
          {g.items.length === 0 ? (
            <div className="card empty">Nothing here yet.</div>
          ) : (
            <table>
              <thead><tr><th style={{ width: 130 }}>Date</th><th>Event</th><th>Source</th><th>Confidence</th><th>Status</th><th></th></tr></thead>
              <tbody>
                {g.items.map((e) => (
                  <tr key={e.id}>
                    <td>
                      <input type="date" value={e.event_date || ""} onChange={(ev) => patch(e.id, { event_date: ev.target.value })} />
                    </td>
                    <td>
                      <input value={e.event} onChange={(ev) => patch(e.id, { event: ev.target.value })} />
                    </td>
                    <td className="small muted">{e.document_source || "manual"}</td>
                    <td>
                      <select value={e.confidence} onChange={(ev) => patch(e.id, { confidence: ev.target.value })}>
                        {CONFIDENCES.map((s) => <option key={s} value={s}>{s}</option>)}
                      </select>
                    </td>
                    <td>
                      <select value={e.status} onChange={(ev) => patch(e.id, { status: ev.target.value })}>
                        {STATUSES.map((s) => <option key={s} value={s}>{s}</option>)}
                      </select>
                    </td>
                    <td><button className="btn danger small" onClick={() => remove(e.id)}>Delete</button></td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </div>
      ))}
    </div>
  );
}
