import { useEffect, useRef, useState } from "react";
import { api, DocumentRec, Fact } from "../api";

export default function Documents() {
  const [docs, setDocs] = useState<DocumentRec[]>([]);
  const [uploading, setUploading] = useState(false);
  const [drag, setDrag] = useState(false);
  const [selected, setSelected] = useState<any | null>(null);
  const [msg, setMsg] = useState<string>("");
  const fileRef = useRef<HTMLInputElement>(null);

  const load = () => api.documents().then(setDocs).catch(() => {});
  useEffect(() => { load(); }, []);

  async function handleFiles(files: FileList | null) {
    if (!files || files.length === 0) return;
    setUploading(true);
    setMsg("");
    try {
      for (const file of Array.from(files)) {
        const res = await api.uploadDocument(file);
        setMsg(
          `Processed "${file.name}" — type: ${res.doc_type}, ` +
          `${res.ocr_used ? "OCR used, " : ""}${res.facts_created} candidate fact(s) extracted.`
        );
      }
      await load();
    } catch (e: any) {
      setMsg("Upload failed: " + e.message);
    } finally {
      setUploading(false);
    }
  }

  async function open(id: number) {
    const d = await api.document(id);
    setSelected(d);
  }

  async function remove(id: number) {
    if (!confirm("Remove this document and its extracted facts?")) return;
    await api.deleteDocument(id);
    if (selected?.id === id) setSelected(null);
    load();
  }

  return (
    <div>
      <h1 className="page-title">Documents</h1>
      <p className="page-desc">
        Upload notices, leases, letters, emails, and photos. PDFs and images are read
        with OCR when needed. Extracted items are candidates that always need your
        verification — nothing is invented.
      </p>

      <div
        className={"dropzone" + (drag ? " drag" : "")}
        onClick={() => fileRef.current?.click()}
        onDragOver={(e) => { e.preventDefault(); setDrag(true); }}
        onDragLeave={() => setDrag(false)}
        onDrop={(e) => { e.preventDefault(); setDrag(false); handleFiles(e.dataTransfer.files); }}
      >
        {uploading ? (
          <span><span className="spinner" /> Reading document…</span>
        ) : (
          <span>Drag files here, or click to choose. PDF, PNG, JPG, TIFF, TXT.</span>
        )}
        <input
          ref={fileRef}
          type="file"
          multiple
          accept=".pdf,.png,.jpg,.jpeg,.tif,.tiff,.bmp,.gif,.webp,.txt,.md"
          style={{ display: "none" }}
          onChange={(e) => handleFiles(e.target.files)}
        />
      </div>
      {msg && <p className="small" style={{ marginTop: 10 }}>{msg}</p>}

      <div className="section" style={{ marginTop: 24 }}>
        <h2>Uploaded documents ({docs.length})</h2>
        {docs.length === 0 ? (
          <div className="card empty">No documents yet.</div>
        ) : (
          <table>
            <thead>
              <tr><th>File</th><th>Type</th><th>OCR</th><th>Added</th><th></th></tr>
            </thead>
            <tbody>
              {docs.map((d) => (
                <tr key={d.id}>
                  <td><button className="btn secondary small" onClick={() => open(d.id)}>{d.filename}</button></td>
                  <td><span className="pill type">{d.doc_type}</span></td>
                  <td>{d.ocr_used ? "yes" : "no"}</td>
                  <td className="small muted">{d.created_at}</td>
                  <td><button className="btn danger small" onClick={() => remove(d.id)}>Remove</button></td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>

      {selected && (
        <div className="section">
          <div className="card">
            <div className="row spread">
              <h2 style={{ margin: 0 }}>{selected.filename}</h2>
              <button className="btn secondary small" onClick={() => setSelected(null)}>Close</button>
            </div>
            <p className="small muted">Type: {selected.doc_type} · OCR: {selected.ocr_used ? "yes" : "no"}</p>

            <h3 style={{ fontSize: 14 }}>Extracted candidate facts ({selected.facts?.length || 0})</h3>
            {(!selected.facts || selected.facts.length === 0) ? (
              <p className="muted small">No candidate facts extracted from this document.</p>
            ) : (
              <table>
                <thead><tr><th>Category</th><th>Fact</th><th>Confidence</th><th>Source snippet</th></tr></thead>
                <tbody>
                  {selected.facts.map((f: Fact) => (
                    <tr key={f.id}>
                      <td><span className="pill type">{f.category}</span></td>
                      <td>{f.fact} {f.needs_verification ? <span className="pill verify">verify</span> : null}</td>
                      <td><span className={"pill " + f.confidence}>{f.confidence}</span></td>
                      <td className="small muted">{f.source}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            )}

            <h3 style={{ fontSize: 14, marginTop: 18 }}>Extracted text</h3>
            <pre className="small" style={{ whiteSpace: "pre-wrap", maxHeight: 260, overflow: "auto", background: "#f8fafc", padding: 12, borderRadius: 8 }}>
              {selected.extracted_text || "(No text extracted.)"}
            </pre>
          </div>
        </div>
      )}
    </div>
  );
}
