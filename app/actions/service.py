from app.auth.rbac import allowed

class ActionService:
    def __init__(self, db): self.db=db

    def prepare(self,user,action_type,entity_id,payload,reason):
        if not allowed(user,"prepare_action"):
            raise PermissionError("Permission denied")
        return self.db.save_proposal(user,action_type,entity_id,payload,reason)

    def execute(self,user,proposal_id,confirm):
        if not confirm:
            return self.db.execute(user,proposal_id,False)
        # Proposal type is fetched inside DB; role gates are conservative.
        # Support agents can prepare but never execute state changes.
        if user.role=="support_agent":
            raise PermissionError("Permission denied")
        return self.db.execute(user,proposal_id,True)
