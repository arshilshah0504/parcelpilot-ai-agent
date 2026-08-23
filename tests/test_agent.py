from app.main import agent
from app.models.schemas import UserContext

def test_multi_step_order_question():
    u=UserContext(user_id="manager",role="support_manager")
    r=agent.run("Can Northstar cancel ORD-1001 without a cancellation fee?",u)
    assert "ORD-1001" in r.answer
    assert r.confidence in {"High","Medium"}
    assert r.documents

def test_permission_denied():
    u=UserContext(user_id="agent",role="support_agent",account_scope=["ACCT-002"])
    r=agent.run("What is the status of ORD-1001?",u)
    assert "Permission denied" in r.answer
