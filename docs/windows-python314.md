# Windows + Python 3.14 setup

This release is explicitly for **CPython 3.14 on Windows**.

## Fastest setup

Open CMD in the project directory and run:

```cmd
scripts\install_windows_py314.cmd
```

That script:
- creates a fresh `.venv` with Python 3.14
- upgrades pip
- installs **binary wheels only**
- refuses source builds
- runs the runtime compatibility check

No Visual Studio or Rust compiler is required for the normal dependency installation.

## Manual setup

```cmd
py -3.14 -m venv .venv
.venv\Scripts\activate
python -m pip install --upgrade pip
python -m pip install --only-binary=:all: -r requirements-windows-py314.txt
python scripts\check_runtime.py
```

The critical Python 3.14 compatibility choices are:
- Streamlit 1.61.1 rather than 1.48.0 because the older release requires pandas `<3`.
- Pandas 3.0.5.
- Pydantic 2.13.4; Pydantic 2.12+ added Python 3.14 support.
- Binary-only installation prevents pip from silently trying to compile Rust/C/C++ dependencies.

## Initialize

```cmd
python scripts\ingest_excel.py
python scripts\rebuild_index.py
```

## Test

```cmd
pytest -q
```

Expected:

```text
6 passed
```

## Run backend

```cmd
uvicorn app.api.server:app --reload --port 8000
```

## Run UI in another terminal

```cmd
.venv\Scripts\activate
streamlit run ui\streamlit_app.py
```

Open:

```text
http://localhost:8501
```

FAISS is not required. The application uses a NumPy/scikit-learn retrieval fallback when FAISS is unavailable.
