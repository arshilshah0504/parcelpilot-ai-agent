# ParcelPilot AI Support & Operations Agent

**Python runtime: 3.14**

A production-oriented Python assessment implementation for the CalQuity AI Engineer challenge. It combines scoped operational data access, document retrieval, source reliability, explicit agent orchestration, safe action confirmation, audit logs, FastAPI, and Streamlit.

## Architecture
- FastAPI backend
- Streamlit internal UI
- Explicit state-machine agent
- PDF ingestion + metadata + chunking + local TF-IDF retrieval
- Pandas/OpenPyXL operational data tool
- SQLite action/audit store
- Role-based access enforced in tool/data layer

## Setup

```bash
py -3.14 -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
```

Windows PowerShell:
```powershell
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
```

## Data ingestion

The supplied assessment pack is already copied into:
- `data/ParcelPilot_Assessment_Data.xlsx`
- `data/documents/*.pdf`

Rebuild the document index:
```bash
python scripts/rebuild_index.py
```

Validate Excel loading and snapshot:
```bash
python scripts/ingest_excel.py
```

## Run

Terminal 1:
```bash
uvicorn app.api.server:app --reload --port 8000
```

Terminal 2:
```bash
streamlit run ui/streamlit_app.py
```

Open the Streamlit URL printed by the command.

## Example queries
- `Can Northstar cancel ORD-1001 without a cancellation fee? Explain why.`
- `Investigate TKT-505 and recommend what support should do.`
- `Why is TKT-502 failing?`
- `What should we do with ORD-1002?`

These are not hard-coded answer fixtures; the application reads the supplied workbook and PDFs.

## Roles
- Support Agent: scoped customer access; can investigate and prepare actions.
- Support Manager: broader support access and action execution.
- Operations Manager: operational analytics and action execution.
- Admin: full mock access.

Change the mock role in the Streamlit sidebar.

## Action safety
The agent may prepare an escalation proposal, but execution requires an explicit confirmation in the UI. State-changing events are written to SQLite audit tables.

## Testing
```bash
pytest -q
```

## Evaluation
```bash
python scripts/evaluate.py
```

The evaluator reports basic citation presence, confidence, and tool-activity signals. A production evaluation harness should add golden labels for retrieval correctness, source precedence, permission outcomes, and action safety.

## Docker
```bash
docker compose up --build
```

The backend exposes:
`GET /api/health`

## Configuration
Secrets are environment variables. See `.env.example`.

## Deployment
The container can be deployed to Render, Railway, AWS, Azure, or GCP. For a small demo, a single container/process is sufficient. For production, separate UI/API, persistent database storage, managed embeddings/vector search, and centralized observability.

## Limitations
- Local TF-IDF retrieval is chosen for deterministic, offline assessment execution; production should add hybrid retrieval and embedding evaluation.
- SLA business-calendar calculations are intentionally not fully implemented because the supplied pack does not provide a holiday/calendar service.
- The action backend records local simulated actions rather than integrating with a live ticketing system.
- The mock authentication is suitable for the assessment UI, not production identity.

## AI coding tool usage
This repository was generated and reviewed with AI assistance, while the implementation was grounded against the supplied assessment documents and workbook. The design intentionally keeps business rules in inspectable Python services and tool-layer authorization rather than relying on model prompts alone.


## Python 3.14 dependency note

This release is intentionally configured for Python 3.14. Streamlit 1.61.1 is used because current Streamlit releases support Python 3.14 and its published dependency allows pandas below major version 4. The previous Streamlit 1.48.0 + pandas 3.x combination was invalid because Streamlit 1.48.0 required pandas `<3`.


## Windows Python 3.14 quick setup

Run from CMD:

```cmd
scripts\install_windows_py314.cmd
```

The installer uses `--only-binary=:all:` so pip will not attempt to compile packages with Rust/MSVC. The project is configured for Python 3.14, including Streamlit 1.61.1, pandas 3.0.5, and Pydantic 2.13.4.


## Submission

The assessment submission artifacts are in `docs/`:
- `architecture.md` — architecture note
- `product.md` — product note
- `demo-script.md` — five-minute demo plan
- `ai-tool-usage.md` — AI coding tool disclosure
- `submission-checklist.md` — final submission checklist

The hosted application is intentionally not claimed in the repository. Add the deployed URL only after verifying a real hosted deployment.
