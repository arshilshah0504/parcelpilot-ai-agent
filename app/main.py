from pathlib import Path
from app.config.settings import settings
from app.services.logging import configure_logging
from app.data.workbook import OperationalData
from app.rag.retriever import Retriever
from app.tools.documents import DocumentTool
from app.tools.operational import OperationalTool
from app.database.db import Database
from app.actions.service import ActionService
from app.agents.state_machine import ParcelPilotAgent
from app.rag.ingest import extract_documents, save_chunks

configure_logging(settings.log_level)

def build_services():
    chunks=settings.data_dir/"ingested"/"chunks.json"
    if not chunks.exists():
        docs=extract_documents(settings.documents_dir)
        save_chunks(docs,chunks)
    data=OperationalData(settings.workbook_path)
    retriever=Retriever(chunks)
    db=Database("parcelpilot.db")
    doc=DocumentTool(retriever)
    op=OperationalTool(data)
    actions=ActionService(db)
    agent=ParcelPilotAgent(op,doc,actions,db)
    return data,doc,op,actions,agent

data,doc_tool,op_tool,action_service,agent=build_services()
