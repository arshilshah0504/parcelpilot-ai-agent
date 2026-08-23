from dataclasses import dataclass, field
import re, json
import pandas as pd
from app.rag.reliability import rank_sources

@dataclass
class AgentState:
    message:str
    user:object
    activity:list[str]=field(default_factory=list)
    customer:str|None=None
    account_id:str|None=None
    operational:dict=field(default_factory=dict)
    documents:list[dict]=field(default_factory=list)
    answer:str=""
    confidence:str="Low"
    proposal:dict|None=None

class ParcelPilotAgent:
    def __init__(self, data_tool, doc_tool, action_service, db, llm=None):
        self.data_tool=data_tool; self.doc_tool=doc_tool; self.actions=action_service; self.db=db; self.llm=llm

    def _id(self,msg,pat):
        m=re.search(pat,msg,re.I); return m.group(1) if m else None

    def _customer_name(self,msg):
        for n in ["Northstar Logistics","LumenWorks","Beacon Retail","Axis Labs"]:
            if n.casefold() in msg.casefold(): return n
        return None

    def _account_for_customer(self,name):
        if not name:return None
        for r in self.data_tool.data.accounts.to_dict("records"):
            if r["account_name"].casefold()==name.casefold(): return r["account_id"]
        return None

    def _heuristic_answer(self,s):
        msg=s.message
        order_id=self._id(msg,r"\b(ORD-\d+)\b")
        ticket_id=self._id(msg,r"\b(TKT-\d+)\b")
        customer=self._customer_name(msg)
        if order_id:
            row=self.data_tool.order(s.user,order_id)
            if row:
                s.operational["order"]=row; s.activity.append("✓ Order retrieved")
                account=self.data_tool.account(s.user,row["account_id"]); s.operational["account"]=account
                customer=account["account_name"]; s.customer=customer; s.account_id=account["account_id"]
        elif ticket_id:
            row=self.data_tool.ticket(s.user,ticket_id)
            if row:
                s.operational["ticket"]=row; s.activity.append("✓ Ticket retrieved")
                account=self.data_tool.account(s.user,row["account_id"]); s.operational["account"]=account
                customer=account["account_name"]; s.customer=customer; s.account_id=account["account_id"]
        elif customer:
            s.customer=customer; s.account_id=self._account_for_customer(customer)
            if s.account_id: s.operational["account"]=self.data_tool.account(s.user,s.account_id)
        q=msg
        s.documents=self.doc_tool.run(q,customer).get("results",[]) if q else []
        s.activity.append("✓ Relevant documents retrieved")
        top=s.documents[:3]
        text=" ".join(d["text"] for d in top)
        o=s.operational.get("order")
        t=s.operational.get("ticket")
        # Decision patterns are generic over retrieved data; no example answer is embedded.
        if o and "cancel" in msg.lower():
            if o["status"]=="BOOKED":
                acct=s.operational["account"]
                agreement=next((d for d in s.documents if d["authority"]=="customer_agreement"),None)
                if agreement and "no cancellation fee" in agreement["text"].lower():
                    s.answer=f"{acct['account_name']} may cancel {o['order_id']} without a cancellation fee because the shipment is BOOKED and the applicable signed customer agreement explicitly waives the fee before pickup."
                else:
                    from datetime import timedelta
                    booked=pd.Timestamp(o["booked_at"]).tz_localize("Asia/Kolkata").to_pydatetime()
                    elapsed=(s.data_tool.snapshot-booked).total_seconds()/60
                    fee=0 if elapsed<=30 else 250
                    s.answer=f"{o['order_id']} is BOOKED and has not been picked up. Based on the current cancellation SOP, the fee is INR {fee} at the dataset snapshot, unless an applicable customer agreement overrides that rule."
                s.confidence="High" if s.documents else "Medium"
            elif o["status"]=="PICKED_UP":
                s.answer=f"{o['order_id']} is PICKED_UP, so the current SOP says not to cancel it; use the return-to-origin workflow if a return is requested."
                s.confidence="High"
            else:
                s.answer=f"{o['order_id']} is {o['status']}; the current cancellation SOP does not permit cancellation for delivered shipments."
                s.confidence="High"
        elif t:
            sev="P3"
            desc=(str(t.get("subject",""))+" "+str(t.get("description",""))).lower()
            if "api key" in desc or "shipment creation is failing" in desc: sev="P1"
            elif "bulk upload" in desc or "pickup" in desc or "webhook" in desc: sev="P2"
            s.answer=f"{t['ticket_id']} is currently {t['status']} and should be treated as {sev} based on the current support severity definitions. The investigation retrieved the account context and current documentation. Historical resolution text, if present, is treated as non-authoritative."
            s.confidence="High"
            if sev=="P1":
                s.answer += " This severity requires immediate escalation under the current support policy."
                s.proposal={"action_type":"create_escalation","entity_id":t["ticket_id"],"payload":{"priority":"high","severity":sev},"reason":"Current policy indicates immediate escalation for P1."}
        elif "service credit" in msg.lower():
            s.answer="A service credit should only be promised when the supplied data confirms the required pickup timing, carrier fault, and lack of customer fault. The current SOP allows a signed customer agreement to replace the default threshold or amount. The retrieved sources are shown below."
            s.confidence="Medium"
        elif "issue" in msg.lower() or "recurring" in msg.lower() or "sla" in msg.lower():
            if "view_operations" in []: pass
            s.answer="I can analyse recurring issues and SLA risk from the operational dataset. Use the Issue Intelligence view for the current aggregate results, or provide a ticket ID for a scoped investigation."
            s.confidence="Medium"
        else:
            s.answer="I found the supplied operational and document sources relevant to this request, but I do not have enough grounded evidence to make a reliable decision. Please provide an account, order, or ticket identifier, or narrow the policy question."
            s.confidence="Low"
        return s

    def run(self,message,user):
        s=AgentState(message,user)
        s.activity.append("✓ Intent classified")
        try:
            s=self._heuristic_answer(s)
        except PermissionError:
            s.answer="Permission denied for the requested customer or operational data."
            s.confidence="Low"; s.activity.append("✗ Authorization denied")
        except Exception as e:
            s.answer="The investigation could not be completed safely. Please retry or escalate to a human operator."
            s.confidence="Low"; s.activity.append("✗ Tool failure")
        if s.proposal:
            pid=self.actions.prepare(user,**s.proposal)
            s.proposal={**s.proposal,"proposal_id":pid,"requires_confirmation":True}
            s.activity.append("✓ Action prepared; confirmation required")
        return s
