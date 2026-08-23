import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import json, os
from app.main import agent
from app.models.schemas import UserContext

cases=[
 {"q":"Can Northstar cancel ORD-1001 without a cancellation fee? Explain why.","role":"support_manager","scope":[]},
 {"q":"Investigate ticket TKT-505 and recommend what support should do.","role":"support_manager","scope":[]},
 {"q":"Why is TKT-502 failing?","role":"support_manager","scope":[]},
]
rows=[]
for c in cases:
    r=agent.run(c["q"],UserContext(user_id="eval",role=c["role"],account_scope=c["scope"]))
    rows.append({"question":c["q"],"confidence":r.confidence,"citations":len(r.documents),"tools":len(r.activity),"answer":r.answer})
print(json.dumps(rows,indent=2,default=str))
print("citation_presence_rate=",sum(x["citations"]>0 for x in rows)/len(rows))
