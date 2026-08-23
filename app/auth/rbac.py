from app.models.schemas import UserContext

PERMS={
 "support_agent":{"view_support","prepare_action"},
 "support_manager":{"view_support","view_cross_customer","prepare_action","execute_escalation","execute_ticket_update","execute_follow_up"},
 "operations_manager":{"view_support","view_cross_customer","view_operations","prepare_action","execute_escalation","execute_follow_up"},
 "admin":{"view_support","view_cross_customer","view_operations","prepare_action","execute_escalation","execute_ticket_update","execute_follow_up"},
}

def allowed(user: UserContext, permission: str) -> bool:
    return permission in PERMS.get(user.role,set())

def authorize_account(user: UserContext, account_id: str):
    if user.role in {"support_manager","operations_manager","admin"}:
        return True
    return account_id in user.account_scope

def require(user, permission):
    if not allowed(user, permission):
        raise PermissionError("Permission denied")
