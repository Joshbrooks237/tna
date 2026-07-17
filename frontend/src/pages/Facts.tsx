import { useEffect, useState } from "react";
import { api, Fact } from "../api";

const CATEGORIES = ["date", "name", "address", "amount", "deadline", "legal_ref", "phrase", "signature", "other"];
const CONFIDENCES = ["high", "medium", "low"];

export default function Facts() {
  const [facts, setFacts] = useState<Fact[]>([]);
  const [filter, setFilter] = useState<"all" | "verify" | "verified">("verify");
  const [category, setCategory] = useState("all");
  const [manual, setManual] = useState({ fact: "", category: "phrase", confidence: "medium" });

  const load = () => api.facts().then(setFacts).catch(() => {});
  useEffect(() => { load(); }, []);

  const shown = facts.filter((f) => {
    if (filter === "verify" && !f.needs_verification) return false;
    if (filter === "verified" && f.needs_verification) return false;
    if (category !== "all" && f.category !== category) return false;
    return true;
  });

  async function verify(id: number) {
    await api.updateFact(id, { needs_verification: 0, confidence: "high" } as any);
    load();
  }
  async function unverify(id: number) {
    await api.updateFact(id, { needs_verification: 1 } as any);
    load();
  }
  async function remove(id: number) {
    await api.deleteFact(id);
    load();
  }
  async function patch(id: number, p: Partial<Fact>) {
    await api.updateFact(id, p as any);
    load();
  }
  async function addManual() {
    if (!manual.fact.trim()) return;
    await api.createFact({
      fact: manual.fact.trim(),
      category: manual.category,
      confidence: manual.confidence,
      needs_verification: true,
      source: "manual entry",
    } as any);
    setManual({ fact: "", category: "phrase", confidence: "medium" });
    load();
  }

  return (
    <div>
      <h1 className="page-title">Facts to Verify</h1>
      <p className="page-desc">
        Every extracted item is a candidate. Confirm it against the original document,
        edit it if needed, or discard it. Nothing here is assumed true until you say so.
      </p>

      <div className="banner">
        Format for each item: <strong>FACT</strong> · <strong>SOURCE</strong> ·{" "}
        <strong>CONFIDENCE</strong> · <strong>NEEDS VERIFICATION</strong>
      </div>

      <div className="card section">
        <h2 style={{ marginTop: 0 }}>Add a fact manually</h2>
        <div className="row">
          <div style={{ flex: 1, minWidth: 220 }}>
            <label>Fact</label>
            <input
              value={manual.fact}
              placeholder="e.g. Notice was posted on the front door"
              onChange={(e) => setManual({ ...manual, fact: e.target.value })}
            />
          </div>
          <div style={{ width: 140 }}>
            <label>Category</label>
            <select value={manual.category} onChange={(e) => setManual({ ...manual, category: e.target.value })}>
              {CATEGORIES.map((c) => <option key={c} value={c}>{c}</option>)}
            </select>
          </div>
          <div style={{ width: 120 }}>
            <label>Confidence</label>
            <select value={manual.confidence} onChange={(e) => setManual({ ...manual, confidence: e.target.value })}>
              {CONFIDENCES.map((c) => <option key={c} value={c}>{c}</option>)}
            </select>
          </div>
          <div style={{ alignSelf: "flex-end" }}>
            <button className="btn" onClick={addManual}>Add</button>
          </div>
        </div>
      </div>

      <div className="row" style={{ marginBottom: 14 }}>
        <button className={"btn small " + (filter === "verify" ? "" : "secondary")} onClick={() => setFilter("verify")}>
          Needs verification ({facts.filter((f) => f.needs_verification).length})
        </button>
        <button className={"btn small " + (filter === "verified" ? "" : "secondary")} onClick={() => setFilter("verified")}>
          Verified ({facts.filter((f) => !f.needs_verification).length})
        </button>
        <button className={"btn small " + (filter === "all" ? "" : "secondary")} onClick={() => setFilter("all")}>
          All ({facts.length})
        </button>
        <select style={{ width: 160 }} value={category} onChange={(e) => setCategory(e.target.value)}>
          <option value="all">All categories</option>
          {CATEGORIES.map((c) => <option key={c} value={c}>{c}</option>)}
        </select>
      </div>

      {shown.length === 0 ? (
        <div className="card empty">
          {filter === "verify"
            ? "Nothing waiting for verification. Upload documents or add facts manually."
            : "No facts in this view."}
        </div>
      ) : (
        <table>
          <thead>
            <tr>
              <th>Category</th>
              <th>Fact</th>
              <th>Source</th>
              <th>Confidence</th>
              <th>Status</th>
              <th></th>
            </tr>
          </thead>
          <tbody>
            {shown.map((f) => (
              <tr key={f.id}>
                <td>
                  <select value={f.category} onChange={(e) => patch(f.id, { category: e.target.value })}>
                    {CATEGORIES.map((c) => <option key={c} value={c}>{c}</option>)}
                  </select>
                </td>
                <td>
                  <input value={f.fact} onChange={(e) => patch(f.id, { fact: e.target.value })} />
                </td>
                <td className="small muted" style={{ maxWidth: 220 }}>{f.source || "—"}</td>
                <td>
                  <select value={f.confidence} onChange={(e) => patch(f.id, { confidence: e.target.value })}>
                    {CONFIDENCES.map((c) => <option key={c} value={c}>{c}</option>)}
                  </select>
                </td>
                <td>
                  {f.needs_verification
                    ? <span className="pill verify">verify</span>
                    : <span className="pill confirmed">verified</span>}
                </td>
                <td>
                  <div className="row">
                    {f.needs_verification ? (
                      <button className="btn small" onClick={() => verify(f.id)}>Confirm</button>
                    ) : (
                      <button className="btn secondary small" onClick={() => unverify(f.id)}>Unconfirm</button>
                    )}
                    <button className="btn danger small" onClick={() => remove(f.id)}>Discard</button>
                  </div>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </div>
  );
}
