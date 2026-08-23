# Architecture

```mermaid
flowchart LR
  UI[Streamlit UI] --> API[FastAPI]
  API --> AG[Explicit Agent State Machine]
  AG --> DOC[Document Search]
  AG --> OP[Operational Data Tool]
  AG --> ACT[Action Service]
  DOC --> RAG[PDF -> chunks -> TF-IDF retrieval -> reliability ranking]
  OP --> XLSX[Excel snapshot]
  ACT --> DB[(SQLite + audit log)]
```

## Agent design
The submission uses an explicit state-machine architecture rather than hiding orchestration inside one prompt. It classifies the request, extracts entity identifiers, retrieves scoped structured data, retrieves document evidence, ranks sources by authority/applicability/freshness, produces a concise decision, and can prepare an action.

## RAG
PDFs are discovered automatically from `data/documents`. Each page is extracted, chunked, and stored with document name, page, authority, status, customer, and chunk ID. Retrieval uses a local lexical TF-IDF index to remain runnable without a hosted embedding service. The abstraction can be replaced with FAISS + embeddings without changing the tool contract.

## Source reliability
Signed customer agreements outrank current policy when their clause applies. Current policy outranks current product/SOP documentation, and deprecated policy is deliberately down-ranked. Historical ticket resolutions are not used as authoritative policy.

## Structured data
Pandas/OpenPyXL loads the workbook and uses its README snapshot timestamp for time-sensitive calculations. No arbitrary SQL or Python is exposed to the model.

## Access control
Every operational lookup takes a `UserContext`. Support agents are scoped to explicit account IDs; manager/operations/admin roles have broader access. Authorization occurs before the row is returned.

## Actions
Actions follow prepare -> explicit confirmation -> execute. SQLite stores proposals and audit records. Support agents cannot execute state-changing actions.

## Trade-offs
A local TF-IDF retriever is intentionally used for a small assessment pack: it has zero external service cost and deterministic behavior. A production deployment would use a hybrid lexical/vector retriever and a real embedding model, with offline retrieval evaluation.

## Privacy and reliability
Errors are sanitized, customer scope is enforced in tools, and the UI shows tool activity and citations rather than hidden chain-of-thought.
