from app.config.settings import settings
from app.rag.ingest import extract_documents, save_chunks
docs=extract_documents(settings.documents_dir)
save_chunks(docs, settings.data_dir/"ingested"/"chunks.json")
print(f"Ingested {len(docs)} document chunks.")
