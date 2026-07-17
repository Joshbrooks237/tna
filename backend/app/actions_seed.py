"""Starter checklist for the Ventura County tenant case.

These are organizational prompts, not legal advice. Edit or mark done as you go.
"""

# (title, category, notes, priority)
# category: gather | verify | legal | logistics | negotiate | attorney
# priority: high | medium | low
ACTIONS_SEED = [
    (
        "Upload the termination / 60-day notice (all pages, including any attachments)",
        "gather",
        "Photograph or scan the full notice, front and back, plus any envelope or proof of service.",
        "high",
    ),
    (
        "Upload the lease or rental agreement (or the most recent renewal)",
        "gather",
        "If the original lease is missing, upload any later written agreement, rent receipts, or emails that show the terms.",
        "high",
    ),
    (
        "Upload any prior rent-increase notices from the last few years",
        "gather",
        "These can show whether the owner treated the home as covered by AB 1482 or claimed an exemption.",
        "high",
    ),
    (
        "Note exactly how and when the termination notice was delivered",
        "verify",
        "Personal delivery, posted on door, mailed, emailed, left with someone else? Write the date and who found it.",
        "high",
    ),
    (
        "Confirm who currently owns the property (heirs, estate, trust, LLC)",
        "verify",
        "Check any documents you have, county recorder / assessor records, or ask the property manager in writing. Ownership type affects AB 1482 exemption analysis.",
        "high",
    ),
    (
        "Check whether any past notice contained AB 1482 exemption language",
        "verify",
        "Look for wording about the home being exempt as a single-family residence and any required statutory disclosure.",
        "high",
    ),
    (
        "Count the actual days from notice service to the stated move-out date",
        "verify",
        "Write both dates and the day count. A '~60 day' notice may or may not be enough depending on how days are counted.",
        "medium",
    ),
    (
        "List every person named on the notice (including deceased names)",
        "verify",
        "Note any incorrect, missing, or deceased names and which document they appear on.",
        "medium",
    ),
    (
        "Look up whether the property address is in a city with local tenant protections",
        "legal",
        "Ventura County cities differ. Confirm the exact jurisdiction and check city / county websites for local just-cause or relocation rules.",
        "medium",
    ),
    (
        "Run the multi-perspective panel, then Red Team",
        "legal",
        "Use Perspectives after uploading key documents. Then use Challenge This Analysis to avoid confirmation bias.",
        "medium",
    ),
    (
        "Export a lawyer packet (PDF) before your attorney meeting",
        "attorney",
        "Bring the packet plus original documents. The packet is organization only — the attorney decides what matters.",
        "high",
    ),
    (
        "Contact a California housing attorney or legal aid for a consultation",
        "attorney",
        "This tool does not replace legal advice. Ask about coverage, notice validity, relocation, and negotiation options.",
        "high",
    ),
    (
        "Draft a calm written request for extra move-out time (do not send until attorney review if possible)",
        "negotiate",
        "Keep it factual and cooperative. The family is not trying to avoid moving — ask for a practical extension.",
        "medium",
    ),
    (
        "Ask whether relocation assistance or cash-for-keys is on the table",
        "negotiate",
        "Frame as a practical question after you understand coverage. Do not threaten; keep records of all offers.",
        "medium",
    ),
    (
        "Back-plan a move timeline from the stated vacate date",
        "logistics",
        "Work backward: packing, donations, trash, utilities, school/work days off, cleaning, key return.",
        "high",
    ),
    (
        "Get POD / storage quotes for a long-term household",
        "logistics",
        "Compare portable container vs. traditional storage. Measure large furniture first. Ask about delivery lead times.",
        "medium",
    ),
    (
        "Research temporary housing options (friends, short-term rental, extended stay)",
        "logistics",
        "List 2–3 options with costs and earliest availability. Reduce last-minute pressure.",
        "medium",
    ),
    (
        "Set aside a simple cash buffer for deposits, movers, and unexpected fees",
        "logistics",
        "Even a modest reserve reduces stress. Track moving costs in one place.",
        "medium",
    ),
]
