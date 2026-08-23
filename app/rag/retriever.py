from pathlib import Path
import json, numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer

try:
    import faiss
except ImportError:
    faiss = None

class Retriever:
    def __init__(self, chunks_path):
        self.chunks=json.loads(Path(chunks_path).read_text())
        self.vectorizer=TfidfVectorizer(stop_words="english", ngram_range=(1,2), max_features=10000)
        self.matrix=self.vectorizer.fit_transform([c["text"] for c in self.chunks]).astype("float32").toarray()
        norms=np.linalg.norm(self.matrix,axis=1,keepdims=True); self.matrix/=np.maximum(norms,1e-12)
        self.index=None
        if faiss is not None:
            self.index=faiss.IndexFlatIP(self.matrix.shape[1])
            self.index.add(self.matrix)

    def search(self, query, customer=None, k=6):
        q=self.vectorizer.transform([query]).astype("float32").toarray()
        q/=np.maximum(np.linalg.norm(q,axis=1,keepdims=True),1e-12)
        if self.index is not None:
            scores, idxs=self.index.search(q, min(max(k*3,k), len(self.chunks)))
            pairs=list(zip(scores[0],idxs[0]))
        else:
            sims=(self.matrix @ q[0])
            idxs=np.argsort(-sims)[:min(max(k*3,k),len(self.chunks))]
            pairs=[(sims[i],i) for i in idxs]
        results=[]
        for score,i in pairs:
            if i < 0: continue
            x=dict(self.chunks[i]); x["score"]=float(score)
            if customer and x.get("customer") and customer.casefold() not in x["customer"].casefold():
                x["applicability"]="not_customer_specific"
            elif x.get("customer"):
                x["applicability"]="customer_specific"
            else:
                x["applicability"]="general"
            x["freshness"]="current" if x.get("status") in {"current","active"} else "deprecated"
            results.append(x)
        return results[:k]
