"""Lawyer packet export — Markdown and PDF."""
import io
from datetime import datetime

from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, HRFlowable

DISCLAIMER = (
    "This packet was assembled by a private document-organization tool. It is NOT "
    "legal advice and was not prepared by an attorney. Facts marked 'needs "
    "verification' have not been confirmed. Please review with a qualified "
    "California housing attorney."
)


def build_markdown(meta, facts, timeline, legal, analyses, documents, actions=None) -> str:
    now = datetime.now().strftime("%B %d, %Y %I:%M %p")
    md = []
    md.append(f"# {meta.get('case_title', 'Tenant Case Packet')}")
    md.append(f"*Generated {now}*")
    md.append("")
    md.append(f"> **{DISCLAIMER}**")
    md.append("")

    md.append("## Case Overview")
    md.append(f"- **Location:** {meta.get('location','')}")
    md.append(f"- **Length of tenancy:** {meta.get('tenancy_length','')}")
    md.append(f"- **Situation:** {meta.get('situation','')}")
    md.append(f"- **Goal:** {meta.get('goal','')}")
    md.append("")

    md.append("## Timeline")
    if timeline:
        for t in timeline:
            md.append(f"- **{t.get('event_date') or 'undated'}** [{t.get('status')}] "
                      f"{t.get('event')}"
                      + (f" — _source: {t.get('document_source')}_" if t.get('document_source') else "")
                      + f" (confidence: {t.get('confidence')})")
    else:
        md.append("_No timeline events recorded yet._")
    md.append("")

    md.append("## Documents Reviewed")
    if documents:
        for d in documents:
            md.append(f"- **{d.get('filename')}** — type: {d.get('doc_type')}, "
                      f"OCR used: {'yes' if d.get('ocr_used') else 'no'}")
    else:
        md.append("_No documents uploaded yet._")
    md.append("")

    md.append("## Extracted Facts (all require verification)")
    if facts:
        for f in facts:
            flag = " ⚠️ NEEDS VERIFICATION" if f.get("needs_verification") else ""
            md.append(f"- **{f.get('category')}:** {f.get('fact')} "
                      f"(confidence: {f.get('confidence')}){flag}")
            if f.get("source"):
                md.append(f"  - source: {f.get('source')}")
    else:
        md.append("_No facts extracted yet._")
    md.append("")

    if actions:
        md.append("## Open Action Items")
        for a in actions:
            md.append(f"- [{a.get('priority')}/{a.get('category')}] {a.get('title')}"
                      + (f" — {a.get('notes')}" if a.get("notes") else ""))
        md.append("")

    md.append("## Potential Issues to Investigate (from legal research)")
    for l in legal:
        md.append(f"### {l.get('title')} — {l.get('citation')}")
        md.append(f"- **Relevance:** {l.get('relevance')}")
        md.append(f"- **Uncertainty:** {l.get('uncertainty')}")
        if l.get("source_url"):
            md.append(f"- **Source:** {l.get('source_url')}")
        md.append("")

    if analyses:
        md.append("## Multi-Perspective Analysis Summary")
        for a in analyses:
            tag = " (Red Team)" if a.get("is_red_team") else ""
            md.append(f"### {a.get('agent_name')}{tag}")
            md.append(a.get("content", ""))
            md.append("")

    md.append("## Questions for the Attorney")
    md.append("- Is this single-family home covered by AB 1482, or is it exempt? Was the "
              "required exemption notice ever properly delivered?")
    md.append("- Given the ~17-year tenancy, did the termination notice need to state a "
              "'just cause'? Did it?")
    md.append("- Was the ~60-day notice served in a legally valid manner and for the "
              "correct number of days?")
    md.append("- Does the ownership transfer to heirs affect the exemption or the "
              "validity of the notice?")
    md.append("- Do deceased or incorrect names on the documents affect validity?")
    md.append("- Could relocation assistance apply, and is there any local Ventura "
              "County / city ordinance that adds protections?")
    md.append("")

    md.append("## Important Unknowns")
    unknowns = [t for t in timeline if t.get("status") == "unknown"]
    if unknowns:
        for u in unknowns:
            md.append(f"- {u.get('event')}")
    md.append("- Exact ownership entity type after transfer (individuals, trust, estate, LLC).")
    md.append("- Exact method and date of service of the termination notice.")
    md.append("- Whether prior notices contained AB 1482 exemption language.")
    md.append("")
    md.append(f"---\n\n_{DISCLAIMER}_")
    return "\n".join(md)


def build_pdf(meta, facts, timeline, legal, analyses, documents, actions=None) -> bytes:
    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=letter, topMargin=0.8 * inch,
                            bottomMargin=0.8 * inch, leftMargin=0.9 * inch,
                            rightMargin=0.9 * inch)
    styles = getSampleStyleSheet()
    h1 = styles["Title"]
    h2 = ParagraphStyle("h2", parent=styles["Heading2"], spaceBefore=14, textColor="#1f3a5f")
    h3 = ParagraphStyle("h3", parent=styles["Heading3"], textColor="#2c3e50")
    body = ParagraphStyle("body", parent=styles["BodyText"], spaceAfter=4, leading=14)
    small = ParagraphStyle("small", parent=styles["BodyText"], fontSize=8, textColor="#666")

    def esc(s):
        return (str(s or "")).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

    story = []
    story.append(Paragraph(esc(meta.get("case_title", "Tenant Case Packet")), h1))
    story.append(Paragraph(f"Generated {datetime.now().strftime('%B %d, %Y %I:%M %p')}", small))
    story.append(Spacer(1, 8))
    story.append(Paragraph(f"<b>{esc(DISCLAIMER)}</b>", small))
    story.append(HRFlowable(width="100%", thickness=1, color="#cccccc", spaceBefore=8, spaceAfter=8))

    story.append(Paragraph("Case Overview", h2))
    for label, key in [("Location", "location"), ("Length of tenancy", "tenancy_length"),
                       ("Situation", "situation"), ("Goal", "goal")]:
        story.append(Paragraph(f"<b>{label}:</b> {esc(meta.get(key,''))}", body))

    story.append(Paragraph("Timeline", h2))
    if timeline:
        for t in timeline:
            story.append(Paragraph(
                f"<b>{esc(t.get('event_date') or 'undated')}</b> [{esc(t.get('status'))}] "
                f"{esc(t.get('event'))} (confidence: {esc(t.get('confidence'))})", body))
    else:
        story.append(Paragraph("No timeline events recorded yet.", body))

    story.append(Paragraph("Documents Reviewed", h2))
    if documents:
        for d in documents:
            story.append(Paragraph(
                f"<b>{esc(d.get('filename'))}</b> — type: {esc(d.get('doc_type'))}, "
                f"OCR used: {'yes' if d.get('ocr_used') else 'no'}", body))
    else:
        story.append(Paragraph("No documents uploaded yet.", body))

    story.append(Paragraph("Extracted Facts (all require verification)", h2))
    if facts:
        for f in facts:
            flag = " — NEEDS VERIFICATION" if f.get("needs_verification") else ""
            story.append(Paragraph(
                f"<b>{esc(f.get('category'))}:</b> {esc(f.get('fact'))} "
                f"(confidence: {esc(f.get('confidence'))}){flag}", body))
    else:
        story.append(Paragraph("No facts extracted yet.", body))

    if actions:
        story.append(Paragraph("Open Action Items", h2))
        for a in actions:
            story.append(Paragraph(
                f"• [{esc(a.get('priority'))}/{esc(a.get('category'))}] {esc(a.get('title'))}",
                body))

    story.append(Paragraph("Potential Issues to Investigate", h2))
    for l in legal:
        story.append(Paragraph(f"{esc(l.get('title'))} — {esc(l.get('citation'))}", h3))
        story.append(Paragraph(f"<b>Relevance:</b> {esc(l.get('relevance'))}", body))
        story.append(Paragraph(f"<b>Uncertainty:</b> {esc(l.get('uncertainty'))}", body))

    if analyses:
        story.append(Paragraph("Multi-Perspective Analysis Summary", h2))
        for a in analyses:
            tag = " (Red Team)" if a.get("is_red_team") else ""
            story.append(Paragraph(f"{esc(a.get('agent_name'))}{tag}", h3))
            for para in (a.get("content", "") or "").split("\n"):
                if para.strip():
                    story.append(Paragraph(esc(para.strip().lstrip("#-* ").strip()), body))

    story.append(Paragraph("Questions for the Attorney", h2))
    for q in [
        "Is this home covered by AB 1482, or exempt? Was the exemption notice properly delivered?",
        "Did the termination notice need to state a 'just cause' after ~17 years? Did it?",
        "Was the ~60-day notice served in a legally valid manner and for enough days?",
        "Does the ownership transfer to heirs affect exemption or notice validity?",
        "Do deceased/incorrect names on documents affect validity?",
        "Could relocation assistance apply? Any local Ventura ordinance adding protections?",
    ]:
        story.append(Paragraph(f"• {esc(q)}", body))

    story.append(HRFlowable(width="100%", thickness=1, color="#cccccc", spaceBefore=10, spaceAfter=6))
    story.append(Paragraph(DISCLAIMER, small))

    doc.build(story)
    buf.seek(0)
    return buf.read()
