"""Deterministic fact extraction from document text.

This module uses conservative regular expressions to surface *candidate* facts.
It NEVER invents information: it only reports strings that literally appear in
the extracted text. Every candidate is returned with a category, the exact
matched source snippet, a confidence level, and needs_verification=True so a
human can confirm it.
"""
import re

# --- patterns -------------------------------------------------------------
DATE_PATTERNS = [
    r"\b(?:Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|Jun(?:e)?|Jul(?:y)?|"
    r"Aug(?:ust)?|Sep(?:tember)?|Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?)\s+\d{1,2},?\s+\d{4}\b",
    r"\b\d{1,2}/\d{1,2}/\d{2,4}\b",
    r"\b\d{4}-\d{2}-\d{2}\b",
]
MONEY_PATTERN = r"\$\s?\d{1,3}(?:,\d{3})*(?:\.\d{2})?"
LEGAL_REF_PATTERN = (
    r"(?:Civil\s+Code|Code\s+of\s+Civil\s+Procedure|CCP|Health\s+&?\s*Safety\s+Code|"
    r"AB\s?1482|Government\s+Code|Business\s+(?:and|&)\s+Professions\s+Code)[^\n.]{0,40}"
    r"(?:§|Section|Sec\.?)?\s?\d[\d.\-()a-z]*"
)
ADDRESS_PATTERN = (
    r"\b\d{1,6}\s+[A-Z][A-Za-z0-9.'\-]+(?:\s+[A-Z][A-Za-z0-9.'\-]+){0,4}\s+"
    r"(?:St(?:reet)?|Ave(?:nue)?|Blvd|Boulevard|Rd|Road|Dr(?:ive)?|Ln|Lane|Ct|Court|"
    r"Way|Pl(?:ace)?|Ter(?:race)?|Cir(?:cle)?)\b\.?"
)
ZIP_PATTERN = r"\b\d{5}(?:-\d{4})?\b"

# phrases that commonly matter in termination / tenancy notices
KEY_PHRASES = [
    "just cause", "no-fault", "no fault", "notice to quit", "notice to vacate",
    "termination of tenancy", "60 day", "60-day", "30 day", "30-day",
    "relocation assistance", "unlawful detainer", "cure or quit", "pay or quit",
    "exempt", "exemption", "single-family", "single family",
    "Tenant Protection Act", "AB 1482", "rent increase", "proof of service",
    "personally served", "posted", "certified mail", "estate of", "deceased",
    "heir", "trust", "owner move-in", "owner move in", "vacate the premises",
]


def _find(pattern, text, flags=0):
    return list(dict.fromkeys(m.group(0).strip() for m in re.finditer(pattern, text, flags)))


def _snippet(text: str, match: str, width: int = 60) -> str:
    idx = text.find(match)
    if idx == -1:
        return match
    start = max(0, idx - width)
    end = min(len(text), idx + len(match) + width)
    return "…" + " ".join(text[start:end].split()) + "…"


def extract_facts(text: str) -> list[dict]:
    """Return a list of candidate fact dicts. Never invents data."""
    if not text or not text.strip():
        return []
    facts: list[dict] = []

    def add(fact, category, confidence="medium"):
        facts.append({
            "fact": fact,
            "category": category,
            "source": _snippet(text, fact),
            "confidence": confidence,
            "needs_verification": 1,
        })

    for pat in DATE_PATTERNS:
        for d in _find(pat, text):
            add(d, "date", "medium")

    for m in _find(MONEY_PATTERN, text):
        add(m, "amount", "medium")

    for r in _find(LEGAL_REF_PATTERN, text, re.IGNORECASE):
        add(re.sub(r"\s+", " ", r), "legal_ref", "medium")

    for a in _find(ADDRESS_PATTERN, text):
        add(a, "address", "low")

    lower = text.lower()
    for phrase in KEY_PHRASES:
        if phrase.lower() in lower:
            # capture the phrase with original casing snippet
            add(phrase, "phrase", "medium")

    # dedupe by (fact, category)
    seen = set()
    unique = []
    for f in facts:
        key = (f["fact"].lower(), f["category"])
        if key not in seen:
            seen.add(key)
            unique.append(f)
    return unique


def guess_doc_type(filename: str, text: str) -> str:
    """Score keyword matches so a termination notice that also mentions
    'proof of service' is still classified as a termination notice."""
    name = (filename or "").lower()
    t = (text or "").lower()
    combined = name + " " + t
    scores = {
        "termination_notice": [
            "notice to quit", "notice to vacate", "termination of tenancy",
            "terminate tenancy", "notice to terminate", "sixty day notice",
            "60-day notice", "60 day notice", "30-day notice", "30 day notice",
            "vacate the premises",
        ],
        "rent_increase": ["rent increase", "increase in rent", "new rent", "rent will be increased"],
        "lease": ["lease agreement", "rental agreement", "residential lease", "month-to-month"],
        "email": ["from:", "subject:", "sent:"],
        "proof_of_service": ["proof of service", "declaration of service"],
        "letter": ["dear tenant", "dear sir", "dear madam", "to whom it may concern"],
    }
    best_label, best_score = "other", 0
    for label, kws in scores.items():
        score = sum(1 for k in kws if k in combined)
        # filename hints get a boost
        if label.replace("_", " ") in name or label.split("_")[0] in name:
            score += 2
        if score > best_score:
            best_label, best_score = label, score
    return best_label if best_score > 0 else "other"
