from app.config.settings import settings
from app.rag.ingest import extract_documents
from app.rag.retriever import Retriever
from app.rag.reliability import rank_sources

def test_pdf_ingestion_and_retrieval(tmp_path):
    docs=extract_documents(settings.documents_dir)
    assert docs
    p=tmp_path/"chunks.json"
    import json
    p.write_text(json.dumps(docs))
    r=Retriever(p)
    out=r.search("Northstar cancellation fee")
    assert out
    ranked=rank_sources(out)
    assert any(x["authority"]=="customer_agreement" for x in ranked)
