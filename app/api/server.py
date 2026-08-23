from fastapi import FastAPI, HTTPException
from app.main import data, op_tool, action_service, agent
from app.models.schemas import *
from app.auth.rbac import allowed

app=FastAPI(title="ParcelPilot AI Support & Operations Agent", version="1.0.0")

@app.get("/api/health")
def health():
    return {"status":"ok","dataset_snapshot":str(data.snapshot)}

@app.post("/api/chat",response_model=ChatResponse)
def chat(req:ChatRequest):
    result=agent.run(req.message,req.user)
    return ChatResponse(answer=result.answer,confidence=result.confidence,
        sources=[Source(document_name=x["document_name"],page_number=x["page_number"],authority=x["authority"],applicability=x["applicability"],freshness=x["freshness"],score=x["score"]) for x in result.documents[:5]],
        tool_activity=result.activity, action_proposal=result.proposal)

@app.post("/api/actions/prepare")
def prepare(req:PrepareActionRequest):
    try:
        pid=action_service.prepare(req.user,req.action_type,req.entity_id,req.payload,req.reason)
        return {"proposal_id":pid,"requires_confirmation":True}
    except PermissionError as e: raise HTTPException(403,str(e))

@app.post("/api/actions/execute")
def execute(req:ExecuteActionRequest):
    try: return action_service.execute(req.user,req.proposal_id,req.confirm)
    except PermissionError as e: raise HTTPException(403,str(e))
    except ValueError as e: raise HTTPException(404,str(e))

@app.get("/api/tickets/{ticket_id}")
def ticket(ticket_id:str,user_id:str,role:str,account_scope:str=""):
    user=UserContext(user_id=user_id,role=role,account_scope=[x for x in account_scope.split(",") if x])
    try:
        r=op_tool.ticket(user,ticket_id)
        if not r: raise HTTPException(404,"Ticket not found")
        return r
    except PermissionError: raise HTTPException(403,"Permission denied")

@app.get("/api/orders/{order_id}")
def order(order_id:str,user_id:str,role:str,account_scope:str=""):
    user=UserContext(user_id=user_id,role=role,account_scope=[x for x in account_scope.split(",") if x])
    try:
        r=op_tool.order(user,order_id)
        if not r: raise HTTPException(404,"Order not found")
        return r
    except PermissionError: raise HTTPException(403,"Permission denied")

@app.get("/api/accounts/{account_id}")
def account(account_id:str,user_id:str,role:str,account_scope:str=""):
    user=UserContext(user_id=user_id,role=role,account_scope=[x for x in account_scope.split(",") if x])
    try:
        r=op_tool.account(user,account_id)
        if not r: raise HTTPException(404,"Account not found")
        return r
    except PermissionError: raise HTTPException(403,"Permission denied")

@app.get("/api/issues")
def issues(user_id:str,role:str):
    user=UserContext(user_id=user_id,role=role)
    try: return op_tool.issue_intelligence(user)
    except PermissionError: raise HTTPException(403,"Permission denied")
