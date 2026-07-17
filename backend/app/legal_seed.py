"""Seed data for the California housing law research database.

IMPORTANT: This is organizational research scaffolding, NOT legal advice.
Every entry lists its citation, relevance, and known uncertainty. Statute
text changes over time — always verify against official sources and confirm
with a qualified California housing attorney before relying on anything.

Official sources:
- California Legislative Information: https://leginfo.legislature.ca.gov
- Civil Code: https://leginfo.legislature.ca.gov/faces/codes_displayexpandedbranch.xhtml
"""

# (title, citation, category, summary, relevance, uncertainty, source_url)
LEGAL_SEED = [
    (
        "California Tenant Protection Act of 2019 (AB 1482)",
        "Civil Code §§ 1946.2, 1947.12, 1947.13",
        "statute",
        "Establishes statewide 'just cause' eviction protections and annual rent "
        "increase caps for covered residential tenancies. Just-cause protections "
        "generally apply after a tenant has continuously occupied a unit for 12 months.",
        "Directly relevant. A 17-year tenancy would ordinarily be well past the "
        "12-month threshold for just-cause protections IF the unit is covered and "
        "not exempt. Determines whether a 'just cause' reason and, for no-fault "
        "terminations, relocation assistance may be required.",
        "Whether THIS property is 'covered' vs 'exempt' is the central open "
        "question. Single-family homes owned by an individual (not a corporation/REIT) "
        "can be exempt IF proper written exemption notice was given. Ownership "
        "transfer to heirs may affect the exemption analysis. Verify entity type "
        "and whether the required exemption language appeared in notices.",
        "https://leginfo.legislature.ca.gov/faces/codes_displaySection.xhtml?sectionNum=1946.2.&lawCode=CIV",
    ),
    (
        "Just Cause for Termination of Tenancy",
        "Civil Code § 1946.2",
        "notice_requirement",
        "For covered tenancies (12+ months), a termination must state a 'just cause,' "
        "which is either 'at-fault' (e.g. nonpayment, lease violation) or 'no-fault' "
        "(e.g. owner move-in, withdrawal from rental market, substantial remodel, "
        "government order). No-fault just-cause terminations trigger relocation "
        "assistance requirements.",
        "A termination after 17 years, if covered, generally must state a valid just "
        "cause. A generic 60-day notice with no stated just cause may be procedurally "
        "defective for a covered unit. Identify whether the notice states a reason and "
        "which category it falls into.",
        "Depends entirely on coverage/exemption status. The specific stated cause (or "
        "absence of one) on the notice must be examined. 'For cause' curable violations "
        "require a prior notice to cure.",
        "https://leginfo.legislature.ca.gov/faces/codes_displaySection.xhtml?sectionNum=1946.2.&lawCode=CIV",
    ),
    (
        "Single-Family Home / Separate Unit Exemption + Required Notice Language",
        "Civil Code § 1946.2(e)(8) and § 1947.12(d)(5)",
        "exemption",
        "Certain properties are exempt from AB 1482, including single-family homes and "
        "condos owned by natural persons (not a real estate investment trust, "
        "corporation, or LLC with a corporate member). To claim the exemption, the "
        "owner must give the tenant specific statutory written notice. Without that "
        "exact notice, the exemption may not apply.",
        "Highly relevant. If heirs own as natural persons, the home MIGHT be exempt — "
        "but only if the required exemption notice was properly delivered. Missing or "
        "defective exemption language could mean AB 1482 protections still apply.",
        "Confirm the exact statutory exemption wording, whether/when it was delivered, "
        "and the ownership entity type after transfer to heirs (individuals vs. a trust "
        "or LLC). This is a key issue to raise with an attorney.",
        "https://leginfo.legislature.ca.gov/faces/codes_displaySection.xhtml?sectionNum=1947.12.&lawCode=CIV",
    ),
    (
        "Relocation Assistance for No-Fault Just Cause",
        "Civil Code § 1946.2(d)",
        "relocation",
        "For a no-fault just-cause termination of a covered tenancy, the owner must "
        "either pay relocation assistance equal to one month's rent or waive the final "
        "month's rent, and must comply with statutory notice/timing rules.",
        "If the unit is covered and the termination is no-fault, relocation assistance "
        "of roughly one month's rent may be owed. This is one of the family's key "
        "questions (relocation eligibility).",
        "Contingent on coverage and on the termination being a qualifying no-fault "
        "cause. Local Ventura County / city ordinances may impose additional or higher "
        "relocation requirements — check local law too.",
        "https://leginfo.legislature.ca.gov/faces/codes_displaySection.xhtml?sectionNum=1946.2.&lawCode=CIV",
    ),
    (
        "Notice Periods to Terminate a Periodic Tenancy",
        "Civil Code § 1946.1",
        "notice_requirement",
        "For most residential periodic tenancies, if any tenant has lawfully occupied "
        "the unit for one year or more, the landlord must give at least 60 days' written "
        "notice to terminate (30 days in some shorter-tenancy situations).",
        "A 17-year tenancy requires at least 60 days' notice. A '~60 day' notice may "
        "satisfy the minimum period — but the exact number of days, the service date, "
        "and the move-out date should be counted precisely.",
        "Count the actual days between valid service and the stated move-out date. Note "
        "that § 1946.1 governs the notice period, while § 1946.2 governs whether a just "
        "cause is required at all for covered units.",
        "https://leginfo.legislature.ca.gov/faces/codes_displaySection.xhtml?sectionNum=1946.1.&lawCode=CIV",
    ),
    (
        "Manner of Service of Notices",
        "Code of Civil Procedure § 1162",
        "delivery",
        "Statutory notices generally must be served by (1) personal delivery, (2) "
        "substituted service (leaving with a suitable person and mailing), or (3) "
        "posting and mailing when the tenant cannot be found. Improper service can "
        "invalidate a notice.",
        "How the ~60-day notice was delivered matters. Improper service (e.g. only "
        "emailed, or slipped under a door without mailing) may be a procedural defect "
        "worth raising with an attorney.",
        "Confirm exactly how and when the notice was delivered and whether a proof of "
        "service exists. Requirements differ between eviction (unlawful detainer) "
        "notices and simple termination notices.",
        "https://leginfo.legislature.ca.gov/faces/codes_displaySection.xhtml?sectionNum=1162.&lawCode=CCP",
    ),
    (
        "Successor Owner / Ownership Transfer Obligations",
        "Civil Code §§ 1946.2, 1962 (owner identity disclosure)",
        "ownership",
        "A new owner (including heirs) generally takes title subject to the existing "
        "tenancy and its protections. Owners must disclose the identity of the person "
        "authorized to manage and receive notices/rent. AB 1482 protections and the "
        "tenant's length of occupancy continue across an ownership change.",
        "Ownership passed to heirs after the original owner died. The 17-year tenancy "
        "and any AB 1482 coverage generally carry over. Deceased owner or manager names "
        "on documents, or failure to disclose the new owner, may be relevant issues.",
        "Confirm how title is now held (individual heirs, an estate, a trust, or an "
        "LLC) because entity type affects the exemption analysis. Probate status of the "
        "estate may also matter. Verify with an attorney and property records.",
        "https://leginfo.legislature.ca.gov/faces/codes_displaySection.xhtml?sectionNum=1962.&lawCode=CIV",
    ),
    (
        "Deceased Person Named on Notices / Correct Party",
        "General — proper party & notice validity",
        "documentation",
        "A termination or eviction notice generally must be issued by the current owner "
        "or their authorized agent and correctly identify the parties. Notices naming a "
        "deceased owner as the serving party, or misidentifying tenants, may raise "
        "questions about validity and authority.",
        "The user noted deceased names appearing on documents. Whether a notice signed "
        "or issued in the name of the deceased former owner is valid, or whether the "
        "heirs had authority when it was served, is a concrete issue to flag.",
        "This is fact- and document-specific. Effect on validity is uncertain and must "
        "be assessed by an attorney reviewing the actual notice and the timing of the "
        "ownership transfer / probate.",
        "https://leginfo.legislature.ca.gov/",
    ),
    (
        "Rent Increase Caps and History",
        "Civil Code § 1947.12",
        "statute",
        "For covered units, annual rent increases are capped (generally 5% plus local "
        "CPI, up to a 10% maximum in any 12-month period). Past rent increase notices "
        "can reveal whether the owner treated the unit as covered or exempt.",
        "Prior rent increase documents are evidence. If past increases exceeded the cap "
        "without exemption notice, that supports coverage; if exemption language was "
        "used, that supports an exemption claim. Either way the paperwork is informative.",
        "Requires reviewing the actual amounts, dates, and any exemption language on "
        "prior rent increase notices. Local CPI figures for Ventura County must be "
        "verified for the relevant years.",
        "https://leginfo.legislature.ca.gov/faces/codes_displaySection.xhtml?sectionNum=1947.12.&lawCode=CIV",
    ),
    (
        "Local Ordinances — Ventura County & Cities",
        "Local municipal codes (verify jurisdiction)",
        "local",
        "Some California cities and counties have local rent stabilization or 'just "
        "cause' ordinances that provide protections beyond AB 1482, including higher "
        "relocation payments or additional notice requirements. Which rules apply "
        "depends on the exact property address / jurisdiction.",
        "Depending on the exact address (incorporated city vs. unincorporated Ventura "
        "County), a local ordinance could add protections or relocation assistance on "
        "top of state law.",
        "Must confirm the precise jurisdiction of the property and check for any local "
        "ordinance in effect. Unincorporated county areas and each city differ. Verify "
        "current local law directly.",
        "https://www.ventura.org/",
    ),
]
