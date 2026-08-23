from pathlib import Path
from pypdf import PdfReader
import re, json, hashlib

def classify_document(text, filename):
    head=re.sub(r"\s+"," ",text[:3000]).lower()
    if "deprecated" in head and ("support policy" in head or "superseded" in head):
        return {"authority":"deprecated_policy","status":"deprecated","customer":None}
    if "enterprise agreement" in head or "service agreement" in head:
        m=re.search(r"customer:\s*([^\n]+?)(?:term:|status:|plan:|$)", head, re.I)
        customer=m.group(1).strip() if m else None
        return {"authority":"customer_agreement","status":"active","customer":customer}
    if "support policy" in head and "current" in head:
        return {"authority":"current_policy","status":"current","customer":None}
    if "status: current" in head:
        return {"authority":"current_product_or_sop","status":"current","customer":None}
    return {"authority":"unknown","status":"unknown","customer":None}

def chunk_text(text, max_chars=1400, overlap=180):
    text=re.sub(r"\s+"," ",text).strip()
    out=[]; start=0
    while start < len(text):
        end=min(len(text), start+max_chars)
        if end < len(text):
            cut=text.rfind(". ", start, end)
            if cut > start+400: end=cut+1
        out.append(text[start:end].strip())
        if end>=len(text): break
        start=max(end-overlap, start+1)
    return out

def extract_documents(doc_dir: Path):
    docs=[]
    for path in sorted(doc_dir.glob("*.pdf")):
        reader=PdfReader(str(path))
        full="\n".join((p.extract_text() or "") for p in reader.pages)
        meta=classify_document(full, path.name)
        for page_no,p in enumerate(reader.pages,1):
            txt=p.extract_text() or ""
            for i,ch in enumerate(chunk_text(txt)):
                docs.append({
                    "document_name":path.name,"document_type":"pdf","page_number":page_no,
                    "chunk_id":hashlib.sha1(f"{path.name}:{page_no}:{i}".encode()).hexdigest()[:12],
                    "text":ch,**meta
                })
    return docs

def save_chunks(docs, out):
    Path(out).parent.mkdir(parents=True,exist_ok=True)
    Path(out).write_text(json.dumps(docs,indent=2),encoding="utf-8")
