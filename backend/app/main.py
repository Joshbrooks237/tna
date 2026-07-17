"""California Tenant Rights Case Intelligence System — backend API.

Runs on http://localhost:7077. Serves the built React frontend (if present)
and exposes the /api endpoints. All data stays on the local machine.

NOTE: This tool is a legal RESEARCH and document-organization assistant. It is
NOT a lawyer and does not provide legal advice.
"""
import os
import shutil
import uuid
from datetime import datetime

from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response, FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from .database import db, init_db, UPLOAD_DIR
from . import ocr, extract, ai, export

app = FastAPI(title="Tenant Rights Case Intelligence System", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # local-only tool
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def _startup():
    init_db()


# --------------------------------------------------------------------------
# helpers
# --------------------------------------------------------------------------
def rows(cur):
    return [dict(r) for r in cur.fetchall()]


def get_meta(conn) -> dict:
    cur = conn.execute("SELECT key, value FROM case_meta")
    return {r["key"]: r["value"] for r in cur.fetchall()}


def gather_case(conn):
    meta = get_meta(conn)
    facts = rows(conn.execute("SELECT * FROM facts ORDER BY id"))
    timeline = rows(conn.execute("SELECT * FROM timeline_events ORDER BY event_date IS NULL, event_date"))
    legal = rows(conn.execute("SELECT * FROM legal_entries ORDER BY id"))
    documents = rows(conn.execute("SELECT * FROM documents ORDER BY id"))
    analyses = rows(conn.execute("SELECT * FROM analyses ORDER BY id"))
    actions = rows(conn.execute(
        "SELECT * FROM actions WHERE status != 'done' ORDER BY "
        "CASE priority WHEN 'high' THEN 0 WHEN 'medium' THEN 1 ELSE 2 END, id"))
    return meta, facts, timeline, legal, documents, analyses, actions


# --------------------------------------------------------------------------
# health & meta
# --------------------------------------------------------------------------
@app.get("/api/health")
def health():
    return {"status": "ok", "ai_configured": ai._provider() is not None,
            "disclaimer": ai.DISCLAIMER}


@app.get("/api/case")
def case_meta():
    with db() as conn:
        return get_meta(conn)


class MetaUpdate(BaseModel):
    key: str
    value: str


@app.put("/api/case")
def update_meta(update: MetaUpdate):
    with db() as conn:
        conn.execute(
            "INSERT INTO case_meta (key, value) VALUES (?, ?) "
            "ON CONFLICT(key) DO UPDATE SET value=excluded.value",
            (update.key, update.value),
        )
    return {"ok": True}


@app.get("/api/summary")
def summary():
    with db() as conn:
        d = conn.execute("SELECT COUNT(*) c FROM documents").fetchone()["c"]
        f = conn.execute("SELECT COUNT(*) c FROM facts").fetchone()["c"]
        fv = conn.execute("SELECT COUNT(*) c FROM facts WHERE needs_verification=1").fetchone()["c"]
        t = conn.execute("SELECT COUNT(*) c FROM timeline_events").fetchone()["c"]
        unknown = conn.execute("SELECT COUNT(*) c FROM timeline_events WHERE status='unknown'").fetchone()["c"]
        a = conn.execute("SELECT COUNT(*) c FROM analyses").fetchone()["c"]
        legal = conn.execute("SELECT COUNT(*) c FROM legal_entries").fetchone()["c"]
        open_actions = conn.execute(
            "SELECT COUNT(*) c FROM actions WHERE status IN ('todo','doing','waiting')"
        ).fetchone()["c"]
        done_actions = conn.execute(
            "SELECT COUNT(*) c FROM actions WHERE status='done'"
        ).fetchone()["c"]
    return {
        "documents": d, "facts": f, "facts_need_verification": fv,
        "timeline_events": t, "unknowns": unknown, "analyses": a, "legal_entries": legal,
        "open_actions": open_actions, "done_actions": done_actions,
        "ai_configured": ai._provider() is not None,
    }


# --------------------------------------------------------------------------
# documents
# --------------------------------------------------------------------------
@app.get("/api/documents")
def list_documents():
    with db() as conn:
        return rows(conn.execute("SELECT * FROM documents ORDER BY id DESC"))


@app.post("/api/documents")
async def upload_document(file: UploadFile = File(...), auto_extract: bool = Form(True)):
    orig = file.filename or "upload"
    ext = os.path.splitext(orig)[1]
    stored_name = f"{uuid.uuid4().hex}{ext}"
    stored_path = os.path.join(UPLOAD_DIR, stored_name)
    with open(stored_path, "wb") as out:
        shutil.copyfileobj(file.file, out)

    text, ocr_used = ocr.extract_text(stored_path, file.content_type or "")
    doc_type = extract.guess_doc_type(orig, text)

    with db() as conn:
        cur = conn.execute(
            "INSERT INTO documents (filename, stored_path, doc_type, mime_type, ocr_used, extracted_text) "
            "VALUES (?,?,?,?,?,?)",
            (orig, stored_path, doc_type, file.content_type, int(ocr_used), text),
        )
        doc_id = cur.lastrowid
        created_facts = 0
        if auto_extract and text.strip():
            extracted = extract.extract_facts(text)
            for f in extracted:
                conn.execute(
                    "INSERT INTO facts (document_id, fact, category, source, confidence, needs_verification) "
                    "VALUES (?,?,?,?,?,?)",
                    (doc_id, f["fact"], f["category"], f["source"], f["confidence"], f["needs_verification"]),
                )
                created_facts += 1
            # auto-add extracted dates to timeline as recollection-grade until verified
            for f in extracted:
                if f["category"] == "date":
                    conn.execute(
                        "INSERT INTO timeline_events (event_date, event, document_id, document_source, confidence, status) "
                        "VALUES (?,?,?,?,?,?)",
                        (f["fact"], f"Date referenced in {orig}", doc_id, orig, "low", "recollection"),
                    )
        doc = dict(conn.execute("SELECT * FROM documents WHERE id=?", (doc_id,)).fetchone())
    return {"document": doc, "text_len": len(text), "ocr_used": ocr_used,
            "facts_created": created_facts, "doc_type": doc_type}


@app.get("/api/documents/{doc_id}")
def get_document(doc_id: int):
    with db() as conn:
        r = conn.execute("SELECT * FROM documents WHERE id=?", (doc_id,)).fetchone()
        if not r:
            raise HTTPException(404, "Document not found")
        facts = rows(conn.execute("SELECT * FROM facts WHERE document_id=? ORDER BY id", (doc_id,)))
    d = dict(r)
    d["facts"] = facts
    return d


@app.get("/api/documents/{doc_id}/file")
def get_document_file(doc_id: int):
    with db() as conn:
        r = conn.execute("SELECT * FROM documents WHERE id=?", (doc_id,)).fetchone()
    if not r or not os.path.exists(r["stored_path"]):
        raise HTTPException(404, "File not found")
    return FileResponse(r["stored_path"], filename=r["filename"])


@app.delete("/api/documents/{doc_id}")
def delete_document(doc_id: int):
    with db() as conn:
        r = conn.execute("SELECT * FROM documents WHERE id=?", (doc_id,)).fetchone()
        if not r:
            raise HTTPException(404, "Document not found")
        if r["stored_path"] and os.path.exists(r["stored_path"]):
            try:
                os.remove(r["stored_path"])
            except OSError:
                pass
        conn.execute("DELETE FROM facts WHERE document_id=?", (doc_id,))
        conn.execute("DELETE FROM documents WHERE id=?", (doc_id,))
    return {"ok": True}


# --------------------------------------------------------------------------
# facts
# --------------------------------------------------------------------------
class FactIn(BaseModel):
    fact: str
    category: str = "phrase"
    source: str | None = None
    confidence: str = "medium"
    needs_verification: bool = True
    document_id: int | None = None


class FactUpdate(BaseModel):
    fact: str | None = None
    category: str | None = None
    source: str | None = None
    confidence: str | None = None
    needs_verification: bool | None = None


@app.get("/api/facts")
def list_facts():
    with db() as conn:
        return rows(conn.execute("SELECT * FROM facts ORDER BY id DESC"))


@app.post("/api/facts")
def create_fact(f: FactIn):
    with db() as conn:
        cur = conn.execute(
            "INSERT INTO facts (document_id, fact, category, source, confidence, needs_verification) "
            "VALUES (?,?,?,?,?,?)",
            (f.document_id, f.fact, f.category, f.source, f.confidence, int(f.needs_verification)),
        )
        return dict(conn.execute("SELECT * FROM facts WHERE id=?", (cur.lastrowid,)).fetchone())


@app.put("/api/facts/{fact_id}")
def update_fact(fact_id: int, u: FactUpdate):
    fields = {k: v for k, v in u.model_dump().items() if v is not None}
    if not fields:
        raise HTTPException(400, "No fields to update")
    if "needs_verification" in fields:
        fields["needs_verification"] = int(fields["needs_verification"])
    sets = ", ".join(f"{k}=?" for k in fields)
    with db() as conn:
        conn.execute(f"UPDATE facts SET {sets} WHERE id=?", (*fields.values(), fact_id))
        r = conn.execute("SELECT * FROM facts WHERE id=?", (fact_id,)).fetchone()
    if not r:
        raise HTTPException(404, "Fact not found")
    return dict(r)


@app.delete("/api/facts/{fact_id}")
def delete_fact(fact_id: int):
    with db() as conn:
        conn.execute("DELETE FROM facts WHERE id=?", (fact_id,))
    return {"ok": True}


# --------------------------------------------------------------------------
# timeline
# --------------------------------------------------------------------------
class EventIn(BaseModel):
    event_date: str | None = None
    event: str
    document_id: int | None = None
    document_source: str | None = None
    confidence: str = "medium"
    status: str = "confirmed"


class EventUpdate(BaseModel):
    event_date: str | None = None
    event: str | None = None
    document_source: str | None = None
    confidence: str | None = None
    status: str | None = None


@app.get("/api/timeline")
def list_timeline():
    with db() as conn:
        return rows(conn.execute(
            "SELECT * FROM timeline_events ORDER BY event_date IS NULL, event_date, id"))


@app.post("/api/timeline")
def create_event(e: EventIn):
    with db() as conn:
        cur = conn.execute(
            "INSERT INTO timeline_events (event_date, event, document_id, document_source, confidence, status) "
            "VALUES (?,?,?,?,?,?)",
            (e.event_date, e.event, e.document_id, e.document_source, e.confidence, e.status),
        )
        return dict(conn.execute("SELECT * FROM timeline_events WHERE id=?", (cur.lastrowid,)).fetchone())


@app.put("/api/timeline/{event_id}")
def update_event(event_id: int, u: EventUpdate):
    fields = {k: v for k, v in u.model_dump().items() if v is not None}
    if not fields:
        raise HTTPException(400, "No fields to update")
    sets = ", ".join(f"{k}=?" for k in fields)
    with db() as conn:
        conn.execute(f"UPDATE timeline_events SET {sets} WHERE id=?", (*fields.values(), event_id))
        r = conn.execute("SELECT * FROM timeline_events WHERE id=?", (event_id,)).fetchone()
    if not r:
        raise HTTPException(404, "Event not found")
    return dict(r)


@app.delete("/api/timeline/{event_id}")
def delete_event(event_id: int):
    with db() as conn:
        conn.execute("DELETE FROM timeline_events WHERE id=?", (event_id,))
    return {"ok": True}


# --------------------------------------------------------------------------
# legal research
# --------------------------------------------------------------------------
class LegalIn(BaseModel):
    title: str
    citation: str | None = None
    category: str | None = None
    summary: str | None = None
    relevance: str | None = None
    uncertainty: str | None = None
    source_url: str | None = None


@app.get("/api/legal")
def list_legal():
    with db() as conn:
        return rows(conn.execute("SELECT * FROM legal_entries ORDER BY id"))


@app.post("/api/legal")
def create_legal(l: LegalIn):
    with db() as conn:
        cur = conn.execute(
            "INSERT INTO legal_entries (title, citation, category, summary, relevance, uncertainty, source_url) "
            "VALUES (?,?,?,?,?,?,?)",
            (l.title, l.citation, l.category, l.summary, l.relevance, l.uncertainty, l.source_url),
        )
        return dict(conn.execute("SELECT * FROM legal_entries WHERE id=?", (cur.lastrowid,)).fetchone())


@app.delete("/api/legal/{entry_id}")
def delete_legal(entry_id: int):
    with db() as conn:
        conn.execute("DELETE FROM legal_entries WHERE id=?", (entry_id,))
    return {"ok": True}


# --------------------------------------------------------------------------
# actions checklist
# --------------------------------------------------------------------------
class ActionIn(BaseModel):
    title: str
    category: str = "gather"
    notes: str | None = None
    priority: str = "medium"
    status: str = "todo"


class ActionUpdate(BaseModel):
    title: str | None = None
    category: str | None = None
    notes: str | None = None
    priority: str | None = None
    status: str | None = None


@app.get("/api/actions")
def list_actions():
    with db() as conn:
        return rows(conn.execute(
            "SELECT * FROM actions ORDER BY "
            "CASE status WHEN 'doing' THEN 0 WHEN 'todo' THEN 1 WHEN 'waiting' THEN 2 ELSE 3 END, "
            "CASE priority WHEN 'high' THEN 0 WHEN 'medium' THEN 1 ELSE 2 END, id"))


@app.post("/api/actions")
def create_action(a: ActionIn):
    with db() as conn:
        cur = conn.execute(
            "INSERT INTO actions (title, category, notes, priority, status) VALUES (?,?,?,?,?)",
            (a.title, a.category, a.notes, a.priority, a.status),
        )
        return dict(conn.execute("SELECT * FROM actions WHERE id=?", (cur.lastrowid,)).fetchone())


@app.put("/api/actions/{action_id}")
def update_action(action_id: int, u: ActionUpdate):
    fields = {k: v for k, v in u.model_dump().items() if v is not None}
    if not fields:
        raise HTTPException(400, "No fields to update")
    fields["updated_at"] = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")
    sets = ", ".join(f"{k}=?" for k in fields)
    with db() as conn:
        conn.execute(f"UPDATE actions SET {sets} WHERE id=?", (*fields.values(), action_id))
        r = conn.execute("SELECT * FROM actions WHERE id=?", (action_id,)).fetchone()
    if not r:
        raise HTTPException(404, "Action not found")
    return dict(r)


@app.delete("/api/actions/{action_id}")
def delete_action(action_id: int):
    with db() as conn:
        conn.execute("DELETE FROM actions WHERE id=?", (action_id,))
    return {"ok": True}


# --------------------------------------------------------------------------
# AI panel
# --------------------------------------------------------------------------
@app.get("/api/agents")
def list_agents():
    return [{"key": k, "name": v["name"], "role": v["role"], "focus": v["focus"]}
            for k, v in ai.AGENTS.items()]


@app.get("/api/analyses")
def list_analyses():
    with db() as conn:
        return rows(conn.execute("SELECT * FROM analyses ORDER BY id DESC"))


class RunAgentIn(BaseModel):
    agent_key: str


@app.post("/api/analyses/run")
def run_agent(body: RunAgentIn):
    if body.agent_key not in ai.AGENTS:
        raise HTTPException(400, "Unknown agent")
    with db() as conn:
        meta, facts, timeline, legal, documents, _, _ = gather_case(conn)
        context = ai.build_case_context(meta, facts, timeline, legal, documents)
        content, model = ai.run_agent(body.agent_key, context, facts, legal)
        agent = ai.AGENTS[body.agent_key]
        cur = conn.execute(
            "INSERT INTO analyses (agent_key, agent_name, content, is_red_team, model_used) "
            "VALUES (?,?,?,?,?)",
            (body.agent_key, agent["name"], content, 0, model),
        )
        return dict(conn.execute("SELECT * FROM analyses WHERE id=?", (cur.lastrowid,)).fetchone())


@app.post("/api/analyses/run_all")
def run_all_agents():
    created = []
    with db() as conn:
        meta, facts, timeline, legal, documents, _, _ = gather_case(conn)
        context = ai.build_case_context(meta, facts, timeline, legal, documents)
        for key, agent in ai.AGENTS.items():
            content, model = ai.run_agent(key, context, facts, legal)
            cur = conn.execute(
                "INSERT INTO analyses (agent_key, agent_name, content, is_red_team, model_used) "
                "VALUES (?,?,?,?,?)",
                (key, agent["name"], content, 0, model),
            )
            created.append(dict(conn.execute("SELECT * FROM analyses WHERE id=?", (cur.lastrowid,)).fetchone()))
    return created


@app.post("/api/analyses/red_team")
def red_team():
    with db() as conn:
        meta, facts, timeline, legal, documents, analyses, _ = gather_case(conn)
        context = ai.build_case_context(meta, facts, timeline, legal, documents)
        prior = [a for a in analyses if not a["is_red_team"]]
        content, model = ai.run_red_team(prior, context)
        cur = conn.execute(
            "INSERT INTO analyses (agent_key, agent_name, content, is_red_team, model_used) "
            "VALUES (?,?,?,?,?)",
            ("red_team", "Red Team Challenge", content, 1, model),
        )
        return dict(conn.execute("SELECT * FROM analyses WHERE id=?", (cur.lastrowid,)).fetchone())


@app.delete("/api/analyses/{analysis_id}")
def delete_analysis(analysis_id: int):
    with db() as conn:
        conn.execute("DELETE FROM analyses WHERE id=?", (analysis_id,))
    return {"ok": True}


# --------------------------------------------------------------------------
# search
# --------------------------------------------------------------------------
@app.get("/api/search")
def search(q: str = ""):
    q = (q or "").strip()
    if not q:
        return {"query": q, "documents": [], "facts": [], "timeline": [], "legal": [], "actions": []}
    like = f"%{q}%"
    with db() as conn:
        documents = rows(conn.execute(
            "SELECT id, filename, doc_type, ocr_used, created_at FROM documents "
            "WHERE filename LIKE ? OR extracted_text LIKE ? OR doc_type LIKE ? ORDER BY id DESC",
            (like, like, like)))
        facts = rows(conn.execute(
            "SELECT * FROM facts WHERE fact LIKE ? OR source LIKE ? OR category LIKE ? ORDER BY id DESC",
            (like, like, like)))
        timeline = rows(conn.execute(
            "SELECT * FROM timeline_events WHERE event LIKE ? OR document_source LIKE ? OR event_date LIKE ?",
            (like, like, like)))
        legal = rows(conn.execute(
            "SELECT * FROM legal_entries WHERE title LIKE ? OR citation LIKE ? OR summary LIKE ? "
            "OR relevance LIKE ? OR uncertainty LIKE ? OR category LIKE ? ORDER BY id",
            (like, like, like, like, like, like)))
        actions = rows(conn.execute(
            "SELECT * FROM actions WHERE title LIKE ? OR notes LIKE ? OR category LIKE ? ORDER BY id",
            (like, like, like)))
    return {"query": q, "documents": documents, "facts": facts,
            "timeline": timeline, "legal": legal, "actions": actions}


# --------------------------------------------------------------------------
# export
# --------------------------------------------------------------------------
@app.get("/api/export/markdown")
def export_markdown():
    with db() as conn:
        meta, facts, timeline, legal, documents, analyses, actions = gather_case(conn)
    md = export.build_markdown(meta, facts, timeline, legal, analyses, documents, actions)
    stamp = datetime.now().strftime("%Y%m%d_%H%M")
    return Response(
        content=md, media_type="text/markdown",
        headers={"Content-Disposition": f'attachment; filename="lawyer_packet_{stamp}.md"'},
    )


@app.get("/api/export/pdf")
def export_pdf():
    with db() as conn:
        meta, facts, timeline, legal, documents, analyses, actions = gather_case(conn)
    pdf = export.build_pdf(meta, facts, timeline, legal, analyses, documents, actions)
    stamp = datetime.now().strftime("%Y%m%d_%H%M")
    return Response(
        content=pdf, media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="lawyer_packet_{stamp}.pdf"'},
    )


# --------------------------------------------------------------------------
# serve built frontend (production). Dev uses the Vite server + proxy.
# --------------------------------------------------------------------------
FRONTEND_DIST = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "frontend", "dist")
if os.path.isdir(FRONTEND_DIST):
    app.mount("/", StaticFiles(directory=FRONTEND_DIST, html=True), name="frontend")
