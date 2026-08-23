# 5-Minute Demo Script

**0:00–0:30 — Problem + architecture**
Show the Streamlit UI and explain: scoped operational lookup + document retrieval + reliability ranking + confirmed actions.

**0:30–1:30 — Operational question**
Ask: `Can Northstar cancel ORD-1001 without a cancellation fee? Explain why.`
Show the order lookup, customer agreement, current SOP, and citations.

**1:30–2:30 — Trust/conflict**
Open the source panel. Explain that current policy is not blindly used when a signed customer agreement applies; deprecated policy is down-ranked.

**2:30–3:15 — Multi-step investigation**
Ask about `TKT-505` or `TKT-502`. Show ticket lookup + current policy/product guide and the concise severity recommendation.

**3:15–4:00 — Action safety**
Use a P1 ticket to show a prepared escalation. Explain that execution is blocked until the user clicks Confirm Action, and that SQLite records the audit event.

**4:00–4:40 — Issue Intelligence**
Switch to Operations Manager and show recurring issue aggregation and affected-customer counts.

**4:40–5:00 — Engineering**
Show the repository structure, tests, ingestion command, and explain the main trade-off: local deterministic retrieval for the assessment, with a clean seam for production embeddings/hybrid retrieval.
