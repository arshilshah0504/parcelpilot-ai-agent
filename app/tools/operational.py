from app.data.workbook import OperationalData
from app.auth.rbac import authorize_account, require
from app.models.schemas import UserContext

class OperationalTool:
    name="query_operational_data"
    def __init__(self,data): self.data=data

    def _check(self,user,account_id):
        require(user,"view_support")
        if not authorize_account(user,account_id): raise PermissionError("Permission denied")

    def order(self,user,order_id):
        row=self.data.order(order_id)
        if not row: return None
        self._check(user,row["account_id"])
        return row

    def ticket(self,user,ticket_id):
        row=self.data.ticket(ticket_id)
        if not row: return None
        self._check(user,row["account_id"])
        return row

    def account(self,user,account_id):
        self._check(user,account_id); return self.data.account(account_id)

    def customer_tickets(self,user,account_id):
        self._check(user,account_id); return self.data.customer_tickets(account_id)

    def customer_orders(self,user,account_id):
        self._check(user,account_id); return self.data.customer_orders(account_id)

    def issue_intelligence(self,user):
        require(user,"view_operations")
        return self.data.issue_intelligence()
