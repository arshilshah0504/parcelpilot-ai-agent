# ParcelPilot — Product Note

## Additional client problem

### Proactive Issue Intelligence

The additional problem addressed is proactive issue detection.

Traditional support workflows are reactive: an agent receives a ticket and investigates it individually.

ParcelPilot's Issue Intelligence capability aggregates operational ticket information to identify:

- recurring issue themes
- affected customers
- P1/P2 concentration
- SLA risk

This helps Operations Managers identify systemic problems before they become larger customer-impacting incidents.

## Why this problem was selected

1. It has leverage across multiple customers.
2. The assessment dataset already contains the necessary operational information.
3. It produces actionable operational insight.
4. It can initially be implemented without autonomous customer-impacting actions.

## What I would build next

### P0 — Production identity and entitlements

Integrate SSO/OIDC and centralized authorization.

Customer access should come from authenticated organizational identity and support assignments rather than mock application roles.

### P0 — Production integrations

Integrate with real:

- ticketing systems
- shipment systems
- customer/account systems

Use typed APIs, idempotency, retries, and audit correlation IDs.

### P1 — Hybrid retrieval

Combine:

- lexical retrieval
- embeddings
- reranking

Create a retrieval evaluation dataset to measure whether the correct policy or agreement appears in the top results.

### P1 — Business-calendar SLA engine

Support:

- business hours
- holidays
- customer-specific calendars
- paused tickets
- escalation schedules

### P1 — Continuous issue detection

Cluster tickets over time and detect sudden increases in issue volume.

### P2 — Human feedback

Allow agents to mark responses as:

- correct
- incorrect
- unsafe

Use this feedback to improve routing, retrieval, and evaluation.

### P2 — Customer communication drafts

Generate approval-ready customer messages grounded in the same evidence used for the internal decision.

## What was intentionally left out

The assessment version intentionally does not include:

- production SSO
- live ticket/shipment mutation APIs
- autonomous state-changing actions
- distributed production vector infrastructure
- complete business-calendar SLA handling
- continuous ML issue clustering
- production observability infrastructure

These were excluded to keep the assessment implementation focused, inspectable, deterministic, and safe.

## Success metric

### Grounded Resolution Rate

The primary metric would be:

> Percentage of eligible investigations resolved without human escalation while maintaining citation correctness and effectively zero unsafe actions.

This combines productivity with trust.

Secondary metrics would include:

- average handling time
- SLA breach rate
- escalation rate
- citation correctness