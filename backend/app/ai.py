"""Multi-perspective AI panel and Red Team mode.

Design goals:
- Present MULTIPLE perspectives, never a single "answer".
- Always frame output as legal RESEARCH and issue-spotting, never legal advice.
- Be transparent about uncertainty and missing information.
- Work WITHOUT any external API key configured (privacy-first). When no LLM is
  configured, each agent returns a structured, deterministic worksheet built
  from the actual case facts so the tool is still useful offline.
- When an API key IS configured (OPENAI_API_KEY or ANTHROPIC_API_KEY), the same
  structured prompt is sent to the model for a richer narrative.
"""
import os
import json

try:
    import httpx
except Exception:  # pragma: no cover
    httpx = None

DISCLAIMER = (
    "This is legal-research and organization support, NOT legal advice. It may be "
    "incomplete or wrong. Confirm everything with a qualified California housing "
    "attorney before relying on it."
)

AGENTS = {
    "tenant_advocate": {
        "name": "Tenant Rights Advocate",
        "role": (
            "Analyze possible tenant protections and possible procedural issues. "
            "Identify what evidence would be needed. Do not guarantee outcomes."
        ),
        "focus": [
            "Which AB 1482 / Civil Code protections might apply given a ~17-year tenancy?",
            "Possible procedural defects in the ~60-day termination notice.",
            "Whether relocation assistance might be owed.",
            "Exactly what evidence would strengthen each point.",
        ],
    },
    "landlord_defense": {
        "name": "Landlord Defense Attorney",
        "role": (
            "Assume the landlord is defending the notice. Explain possible "
            "counterarguments and identify weaknesses in the tenant position."
        ),
        "focus": [
            "How might the owner argue the property is exempt from AB 1482?",
            "How might the 60-day notice be defended as procedurally proper?",
            "Where is the tenant position weakest or most speculative?",
            "What facts would the landlord rely on?",
        ],
    },
    "housing_investigator": {
        "name": "Housing Investigator",
        "role": (
            "Analyze missing documents, timeline inconsistencies, evidence gaps, "
            "and unanswered questions."
        ),
        "focus": [
            "What documents appear to be missing from the case file?",
            "Any inconsistencies among dates, names, or amounts.",
            "The most important unanswered factual questions.",
            "What to gather next.",
        ],
    },
    "negotiation": {
        "name": "Negotiation Specialist",
        "role": (
            "Explore extensions, relocation discussions, settlements, and practical "
            "solutions. The family is not trying to avoid moving."
        ),
        "focus": [
            "Realistic asks: additional time, move-out date flexibility.",
            "Relocation assistance or cash-for-keys framing.",
            "A cooperative, low-conflict negotiation approach.",
            "What leverage the documented facts might provide.",
        ],
    },
    "document_examiner": {
        "name": "Document Examiner",
        "role": (
            "Review uploaded paperwork for missing information, incorrect names, "
            "dates, signatures, inconsistencies, and unclear wording."
        ),
        "focus": [
            "Missing required elements on the notice.",
            "Deceased or incorrect names appearing on documents.",
            "Date and signature problems.",
            "Ambiguous or non-standard wording.",
        ],
    },
    "logistics_planner": {
        "name": "Family Logistics Planner",
        "role": (
            "Analyze the move deadline, POD/storage options, temporary housing, and "
            "financial-risk reduction. Practical and calming."
        ),
        "focus": [
            "A realistic moving timeline working back from the deadline.",
            "Storage / POD strategy for a long-term household.",
            "Temporary housing options to research.",
            "Steps to reduce financial risk and stress.",
        ],
    },
}

RED_TEAM_QUESTIONS = [
    "What assumptions in this analysis may be wrong?",
    "What facts, if different, would change the conclusion?",
    "What would the opposing side argue?",
    "What information is still missing?",
]


def build_case_context(meta: dict, facts: list, timeline: list, legal: list, documents: list) -> str:
    lines = ["CASE METADATA:"]
    for k, v in meta.items():
        lines.append(f"- {k}: {v}")
    lines.append(f"\nDOCUMENTS ON FILE ({len(documents)}):")
    for d in documents[:40]:
        lines.append(f"- [{d.get('doc_type')}] {d.get('filename')}")
    lines.append(f"\nEXTRACTED FACTS ({len(facts)}) — all NEED VERIFICATION:")
    for f in facts[:120]:
        lines.append(f"- ({f.get('category')}, conf={f.get('confidence')}) {f.get('fact')}")
    lines.append(f"\nTIMELINE ({len(timeline)}):")
    for t in timeline[:60]:
        lines.append(f"- {t.get('event_date') or 'undated'} [{t.get('status')}] {t.get('event')}")
    lines.append(f"\nRELEVANT LAW ON FILE ({len(legal)}):")
    for l in legal[:40]:
        lines.append(f"- {l.get('title')} — {l.get('citation')}")
    return "\n".join(lines)


def _provider():
    if os.getenv("ANTHROPIC_API_KEY"):
        return "anthropic"
    if os.getenv("OPENAI_API_KEY"):
        return "openai"
    return None


def _call_llm(system: str, user: str) -> str | None:
    provider = _provider()
    if provider is None or httpx is None:
        return None
    try:
        if provider == "anthropic":
            model = os.getenv("ANTHROPIC_MODEL", "claude-3-5-sonnet-latest")
            r = httpx.post(
                "https://api.anthropic.com/v1/messages",
                headers={
                    "x-api-key": os.environ["ANTHROPIC_API_KEY"],
                    "anthropic-version": "2023-06-01",
                    "content-type": "application/json",
                },
                json={
                    "model": model,
                    "max_tokens": 1500,
                    "system": system,
                    "messages": [{"role": "user", "content": user}],
                },
                timeout=90,
            )
            r.raise_for_status()
            data = r.json()
            return "".join(b.get("text", "") for b in data.get("content", [])), model
        else:
            model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
            r = httpx.post(
                "https://api.openai.com/v1/chat/completions",
                headers={
                    "Authorization": f"Bearer {os.environ['OPENAI_API_KEY']}",
                    "content-type": "application/json",
                },
                json={
                    "model": model,
                    "messages": [
                        {"role": "system", "content": system},
                        {"role": "user", "content": user},
                    ],
                },
                timeout=90,
            )
            r.raise_for_status()
            return r.json()["choices"][0]["message"]["content"], model
    except Exception as e:  # graceful fallback
        return None


def _offline_analysis(agent: dict, context: str, facts: list, legal: list) -> str:
    """Deterministic structured worksheet when no LLM is configured."""
    out = [f"## {agent['name']} — perspective worksheet", "", f"_Role:_ {agent['role']}", ""]
    out.append("> No AI model is configured, so this is a structured, evidence-based "
               "worksheet generated from your case file rather than a written narrative. "
               "Set OPENAI_API_KEY or ANTHROPIC_API_KEY for richer analysis.")
    out.append("")
    out.append("### Questions this perspective focuses on")
    for q in agent["focus"]:
        out.append(f"- {q}")
    out.append("")

    dates = [f["fact"] for f in facts if f.get("category") == "date"][:12]
    amounts = [f["fact"] for f in facts if f.get("category") == "amount"][:12]
    refs = [f["fact"] for f in facts if f.get("category") == "legal_ref"][:12]
    phrases = [f["fact"] for f in facts if f.get("category") == "phrase"][:20]

    out.append("### Relevant items pulled from your documents")
    out.append(f"- Dates found: {', '.join(dates) if dates else '(none extracted yet)'}")
    out.append(f"- Dollar amounts: {', '.join(amounts) if amounts else '(none extracted yet)'}")
    out.append(f"- Legal references: {', '.join(refs) if refs else '(none extracted yet)'}")
    out.append(f"- Key phrases spotted: {', '.join(sorted(set(phrases))) if phrases else '(none extracted yet)'}")
    out.append("")

    out.append("### Potentially relevant law on file")
    for l in legal[:6]:
        out.append(f"- **{l.get('title')}** ({l.get('citation')}): {l.get('relevance')}")
    out.append("")

    out.append("### Suggested next steps for this perspective")
    out.append("- Verify each fact above against the original document.")
    out.append("- Note anything missing that this perspective would want to see.")
    out.append("- Bring the open questions to a qualified California housing attorney.")
    out.append("")
    out.append(f"_{DISCLAIMER}_")
    return "\n".join(out)


def run_agent(agent_key: str, context: str, facts: list, legal: list) -> tuple[str, str]:
    """Return (markdown_content, model_used)."""
    agent = AGENTS[agent_key]
    system = (
        "You are one voice on a multi-perspective legal RESEARCH panel helping a "
        "stressed California tenant organize a housing case BEFORE they see an "
        "attorney. You are NOT a lawyer and must not give legal advice or guarantee "
        "outcomes. Cite statute names/sections when relevant, always flag uncertainty, "
        "and never invent facts that are not in the case file. "
        f"Your assigned role: {agent['name']}. {agent['role']}"
    )
    user = (
        f"{context}\n\nFrom your assigned perspective, address these questions:\n"
        + "\n".join(f"- {q}" for q in agent["focus"])
        + "\n\nRespond in clear markdown. End with an explicit list of what still "
        "needs verification. Do not give legal advice."
    )
    result = _call_llm(system, user)
    if result is None:
        return _offline_analysis(agent, context, facts, legal), "offline"
    content, model = result
    return content + f"\n\n_{DISCLAIMER}_", model


def run_red_team(prior_analyses: list, context: str) -> tuple[str, str]:
    system = (
        "You are a Red Team reviewer whose job is to PREVENT confirmation bias in a "
        "tenant's legal-research case file. You are not a lawyer. Challenge the prior "
        "analyses rigorously and constructively."
    )
    joined = "\n\n---\n\n".join(
        f"### {a['agent_name']}\n{a['content']}" for a in prior_analyses
    ) or "(No prior analyses yet.)"
    user = (
        f"{context}\n\nPRIOR ANALYSES:\n{joined}\n\nNow challenge them. For each of "
        "the following, give specific, case-grounded answers:\n"
        + "\n".join(f"- {q}" for q in RED_TEAM_QUESTIONS)
    )
    result = _call_llm(system, user)
    if result is None:
        out = ["## Red Team Challenge — worksheet", "",
               "> No AI model configured. Use these prompts to challenge the analysis yourself.", ""]
        for q in RED_TEAM_QUESTIONS:
            out.append(f"### {q}")
            out.append("- ")
            out.append("")
        out.append(f"_{DISCLAIMER}_")
        return "\n".join(out), "offline"
    content, model = result
    return content + f"\n\n_{DISCLAIMER}_", model
