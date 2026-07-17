import { useEffect, useState } from "react";
import { api, ActionItem } from "../api";

const CATEGORIES = ["gather", "verify", "legal", "logistics", "negotiate", "attorney"];
const STATUSES = ["todo", "doing", "waiting", "done"];
const PRIORITIES = ["high", "medium", "low"];

const CAT_LABEL: Record<string, string> = {
  gather: "Gather documents",
  verify: "Verify facts",
  legal: "Legal research",
  logistics: "Moving logistics",
  negotiate: "Negotiation",
  attorney: "Attorney prep",
};

export default function Actions() {
  const [items, setItems] = useState<ActionItem[]>([]);
  const [statusFilter, setStatusFilter] = useState("open");
  const [catFilter, setCatFilter] = useState("all");
  const [form, setForm] = useState({ title: "", category: "gather", priority: "medium", notes: "" });

  const load = () => api.actions().then(setItems).catch(() => {});
  useEffect(() => { load(); }, []);

  const shown = items.filter((a) => {
    if (statusFilter === "open" && a.status === "done") return false;
    if (statusFilter === "done" && a.status !== "done") return false;
    if (statusFilter !== "open" && statusFilter !== "done" && statusFilter !== "all" && a.status !== statusFilter) return false;
    if (catFilter !== "all" && a.category !== catFilter) return false;
    return true;
  });

  async function patch(id: number, p: Partial<ActionItem>) {
    await api.updateAction(id, p);
    load();
  }
  async function remove(id: number) {
    await api.deleteAction(id);
    load();
  }
  async function add() {
    if (!form.title.trim()) return;
    await api.createAction({ ...form, status: "todo" });
    setForm({ title: "", category: "gather", priority: "medium", notes: "" });
    load();
  }

  const openCount = items.filter((a) => a.status !== "done").length;
  const doneCount = items.filter((a) => a.status === "done").length;

  return (
    <div>
      <h1 className="page-title">Actions & Checklist</h1>
      <p className="page-desc">
        Practical next steps for documents, verification, legal research, negotiation,
        and moving logistics. Mark items done as you go. This is a checklist — not legal advice.
      </p>

      <div className="grid" style={{ marginBottom: 20 }}>
        <div className="card stat"><div className="num">{openCount}</div><div className="label">Open</div></div>
        <div className="card stat"><div className="num">{doneCount}</div><div className="label">Done</div></div>
      </div>

      <div className="card section">
        <h2 style={{ marginTop: 0 }}>Add an action</h2>
        <div className="row">
          <div style={{ flex: 1, minWidth: 220 }}>
            <label>What needs doing</label>
            <input value={form.title} onChange={(e) => setForm({ ...form, title: e.target.value })}
              placeholder="e.g. Call storage company for POD quote" />
          </div>
          <div style={{ width: 150 }}>
            <label>Category</label>
            <select value={form.category} onChange={(e) => setForm({ ...form, category: e.target.value })}>
              {CATEGORIES.map((c) => <option key={c} value={c}>{CAT_LABEL[c]}</option>)}
            </select>
          </div>
          <div style={{ width: 120 }}>
            <label>Priority</label>
            <select value={form.priority} onChange={(e) => setForm({ ...form, priority: e.target.value })}>
              {PRIORITIES.map((p) => <option key={p} value={p}>{p}</option>)}
            </select>
          </div>
          <div style={{ alignSelf: "flex-end" }}>
            <button className="btn" onClick={add}>Add</button>
          </div>
        </div>
        <div className="field" style={{ marginTop: 10 }}>
          <label>Notes (optional)</label>
          <input value={form.notes} onChange={(e) => setForm({ ...form, notes: e.target.value })} />
        </div>
      </div>

      <div className="row" style={{ marginBottom: 14 }}>
        <button className={"btn small " + (statusFilter === "open" ? "" : "secondary")} onClick={() => setStatusFilter("open")}>Open</button>
        <button className={"btn small " + (statusFilter === "done" ? "" : "secondary")} onClick={() => setStatusFilter("done")}>Done</button>
        <button className={"btn small " + (statusFilter === "all" ? "" : "secondary")} onClick={() => setStatusFilter("all")}>All</button>
        <select style={{ width: 180 }} value={catFilter} onChange={(e) => setCatFilter(e.target.value)}>
          <option value="all">All categories</option>
          {CATEGORIES.map((c) => <option key={c} value={c}>{CAT_LABEL[c]}</option>)}
        </select>
      </div>

      {shown.length === 0 ? (
        <div className="card empty">No actions in this view.</div>
      ) : (
        shown.map((a) => (
          <div className={"card action-item" + (a.status === "done" ? " done" : "")} key={a.id}>
            <div className="row spread">
              <div style={{ flex: 1 }}>
                <div className="row" style={{ marginBottom: 6 }}>
                  <span className={"pill " + (a.priority === "high" ? "low" : a.priority === "medium" ? "medium" : "high")}>
                    {a.priority}
                  </span>
                  <span className="pill type">{CAT_LABEL[a.category] || a.category}</span>
                  <span className={"pill " + (a.status === "done" ? "confirmed" : a.status === "waiting" ? "unknown" : "medium")}>
                    {a.status}
                  </span>
                </div>
                <div style={{ fontWeight: 600, marginBottom: 4 }}>{a.title}</div>
                {a.notes && <div className="small muted">{a.notes}</div>}
              </div>
              <div className="row" style={{ alignItems: "flex-start" }}>
                <select style={{ width: 110 }} value={a.status} onChange={(e) => patch(a.id, { status: e.target.value })}>
                  {STATUSES.map((s) => <option key={s} value={s}>{s}</option>)}
                </select>
                {a.status !== "done" && (
                  <button className="btn small" onClick={() => patch(a.id, { status: "done" })}>Done</button>
                )}
                <button className="btn danger small" onClick={() => remove(a.id)}>Remove</button>
              </div>
            </div>
          </div>
        ))
      )}
    </div>
  );
}
