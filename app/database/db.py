import sqlite3, json, uuid
from pathlib import Path
from datetime import datetime, timezone

class Database:
    def __init__(self, path="parcelpilot.db"):
        self.path=path
        self._init()

    def conn(self): return sqlite3.connect(self.path)

    def _init(self):
        with self.conn() as c:
            c.executescript('''
            CREATE TABLE IF NOT EXISTS users(user_id TEXT PRIMARY KEY, role TEXT, account_scope TEXT);
            CREATE TABLE IF NOT EXISTS action_proposals(proposal_id TEXT PRIMARY KEY, user_id TEXT, action_type TEXT, entity_id TEXT, payload TEXT, reason TEXT, status TEXT, created_at TEXT);
            CREATE TABLE IF NOT EXISTS executed_actions(id INTEGER PRIMARY KEY AUTOINCREMENT, proposal_id TEXT, user_id TEXT, role TEXT, action_type TEXT, entity_id TEXT, result TEXT, confirmed_at TEXT);
            CREATE TABLE IF NOT EXISTS audit_logs(id INTEGER PRIMARY KEY AUTOINCREMENT, user_id TEXT, role TEXT, action TEXT, entity_id TEXT, timestamp TEXT, confirmation_status TEXT, result TEXT);
            CREATE TABLE IF NOT EXISTS follow_up_tasks(id INTEGER PRIMARY KEY AUTOINCREMENT, entity_id TEXT, payload TEXT, created_by TEXT, created_at TEXT);
            CREATE TABLE IF NOT EXISTS ticket_updates(id INTEGER PRIMARY KEY AUTOINCREMENT, ticket_id TEXT, payload TEXT, updated_by TEXT, updated_at TEXT);
            ''')

    def save_proposal(self,user,action_type,entity_id,payload,reason):
        pid=str(uuid.uuid4())
        now=datetime.now(timezone.utc).isoformat()
        with self.conn() as c:
            c.execute("INSERT INTO action_proposals VALUES(?,?,?,?,?,?,?,?)",
                      (pid,user.user_id,action_type,entity_id,json.dumps(payload),reason,"pending",now))
            c.execute("INSERT INTO audit_logs(user_id,role,action,entity_id,timestamp,confirmation_status,result) VALUES(?,?,?,?,?,?,?)",
                      (user.user_id,user.role,"prepare_action",entity_id,now,"pending","proposal created"))
        return pid

    def execute(self,user,pid,confirm):
        with self.conn() as c:
            row=c.execute("SELECT * FROM action_proposals WHERE proposal_id=?",(pid,)).fetchone()
            if not row: raise ValueError("Action proposal not found")
            if row[1]!=user.user_id: raise PermissionError("Proposal ownership mismatch")
            if not confirm: 
                c.execute("UPDATE action_proposals SET status='cancelled' WHERE proposal_id=?",(pid,))
                return {"status":"cancelled"}
            status="executed"
            now=datetime.now(timezone.utc).isoformat()
            payload=json.loads(row[4])
            if row[2]=="create_follow_up_task":
                c.execute("INSERT INTO follow_up_tasks(entity_id,payload,created_by,created_at) VALUES(?,?,?,?)",(row[3],json.dumps(payload),user.user_id,now))
            elif row[2]=="update_ticket":
                c.execute("INSERT INTO ticket_updates(ticket_id,payload,updated_by,updated_at) VALUES(?,?,?,?)",(row[3],json.dumps(payload),user.user_id,now))
            elif row[2]=="create_escalation":
                c.execute("INSERT INTO follow_up_tasks(entity_id,payload,created_by,created_at) VALUES(?,?,?,?)",(row[3],json.dumps({"escalation":payload}),user.user_id,now))
            c.execute("UPDATE action_proposals SET status=? WHERE proposal_id=?",(status,pid))
            c.execute("INSERT INTO executed_actions(proposal_id,user_id,role,action_type,entity_id,result,confirmed_at) VALUES(?,?,?,?,?,?,?)",
                      (pid,user.user_id,user.role,row[2],row[3],"success",now))
            c.execute("INSERT INTO audit_logs(user_id,role,action,entity_id,timestamp,confirmation_status,result) VALUES(?,?,?,?,?,?,?)",
                      (user.user_id,user.role,"execute_action",row[3],now,"confirmed","success"))
        return {"status":"executed","proposal_id":pid}
