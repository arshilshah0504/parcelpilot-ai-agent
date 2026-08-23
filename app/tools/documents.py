from app.rag.retriever import Retriever
from app.rag.reliability import rank_sources, conflict_summary

class DocumentTool:
    name="search_documents"
    def __init__(self, retriever): self.retriever=retriever
    def run(self, query, customer=None):
        rows=rank_sources(self.retriever.search(query,customer))
        return {"results":rows,"conflict":conflict_summary(rows)}
