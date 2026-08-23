from app.database.db import Database
from app.actions.service import ActionService
from app.models.schemas import UserContext

def test_action_requires_confirmation(tmp_path):
    db=Database(str(tmp_path/"x.db")); svc=ActionService(db)
    manager=UserContext(user_id="m",role="support_manager")
    pid=svc.prepare(manager,"create_escalation","TKT-501",{"priority":"high"},"SLA risk")
    assert db.execute(manager,pid,False)["status"]=="cancelled"
