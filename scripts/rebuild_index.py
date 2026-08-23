import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from pathlib import Path
from app.config.settings import settings
from app.rag.ingest import extract_documents, save_chunks
target=settings.data_dir/"ingested"/"chunks.json"
if target.exists(): target.unlink()
docs=extract_documents(settings.documents_dir)
save_chunks(docs,target)
print(f"Rebuilt document index with {len(docs)} chunks.")
