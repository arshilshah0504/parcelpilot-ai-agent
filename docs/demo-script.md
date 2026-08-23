# 5-minute demo script

## 0:00–0:35 — Problem
ParcelPilot support needs one place to investigate tickets/orders while reconciling operational data with current policies, customer agreements, and product documentation.

## 0:35–1:20 — Architecture
Show the architecture diagram in `docs/architecture.md`.

Walk through:
- Streamlit UI
- FastAPI API
- Explicit state-machine agent
- Structured operational tools
- PDF retrieval + source ranking
- Action service + SQLite audit log

Emphasize that authorization is enforced in the tool/data layer, not just in a prompt.

## 1:20–2:20 — Customer-specific cancellation
In the UI as Support Manager ask:

`Can Northstar cancel ORD-1001 without a cancellation fee? Explain why.`

Show:
- order status
- customer agreement retrieval
- current policy retrieval
- source precedence
- answer and citations

Explain that the signed customer agreement overrides the default cancellation rule when its clause applies.

## 2:20–3:15 — Ticket investigation
Ask:

`Investigate TKT-505 and recommend what support should do.`

Show:
- operational ticket lookup
- severity determination
- current support policy
- SLA reasoning
- escalation recommendation

Then show the prepared action.

## 3:15–3:50 — Safe action
Click **Confirm Action**.

Explain:
- preparation and execution are separate
- execution requires explicit confirmation
- role permissions are checked again at execution
- the action is audited

## 3:50–4:25 — Access control
Switch to Support Agent and attempt to access another customer's ticket/order.

Show the backend denial. Explain that authorization happens before data is returned.

## 4:25–4:50 — Issue Intelligence
Switch to Operations Manager.

Show the recurring issue/SLA-risk aggregation and explain that this is the additional client problem selected for the submission: proactive issue detection.

## 4:50–5:00 — Trade-offs and roadmap
Mention:
- deterministic local retrieval for an offline assessment
- production hybrid retrieval/embeddings
- real SSO and ticketing integrations
- business-calendar SLA engine
- continuous issue clustering and feedback evaluation
