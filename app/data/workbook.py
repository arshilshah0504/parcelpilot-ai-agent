from pathlib import Path
import pandas as pd

class OperationalData:
    def __init__(self, workbook_path: Path):
        self.path = workbook_path
        self.reload()

    def reload(self):
        self.readme = pd.read_excel(self.path, sheet_name="README")
        self.accounts = pd.read_excel(self.path, sheet_name="accounts")
        self.orders = pd.read_excel(self.path, sheet_name="orders")
        self.tickets = pd.read_excel(self.path, sheet_name="tickets")
        for df in (self.accounts, self.orders, self.tickets):
            for c in df.columns:
                if c.endswith("_at"):
                    df[c] = pd.to_datetime(df[c], errors="coerce")
        raw = self.readme.iloc[0,1]
        self.snapshot = pd.Timestamp(str(raw).replace(" Asia/Kolkata", "")).tz_localize("Asia/Kolkata").to_pydatetime()

    def _one(self, df, col, value):
        rows = df[df[col].astype(str).str.casefold() == str(value).casefold()]
        return rows.iloc[0].to_dict() if len(rows) else None

    def account(self, account_id): return self._one(self.accounts, "account_id", account_id)
    def order(self, order_id): return self._one(self.orders, "order_id", order_id)
    def ticket(self, ticket_id): return self._one(self.tickets, "ticket_id", ticket_id)

    def customer_search(self, text):
        m=self.accounts["account_name"].astype(str).str.contains(text, case=False, na=False)
        return self.accounts[m].to_dict("records")

    def customer_tickets(self, account_id):
        return self.tickets[self.tickets.account_id.astype(str)==str(account_id)].to_dict("records")

    def customer_orders(self, account_id):
        return self.orders[self.orders.account_id.astype(str)==str(account_id)].to_dict("records")

    def related_issues(self, category=None):
        t=self.tickets.copy()
        if category:
            mask=(t.subject.astype(str)+" "+t.description.astype(str)).str.contains(category, case=False, na=False)
            t=t[mask]
        return t.to_dict("records")

    def issue_intelligence(self):
        t=self.tickets.copy()
        # Severity is derived from current policy definitions, not stored in the workbook.
        text=(t.subject.fillna("").astype(str)+" "+t.description.fillna("").astype(str)).str.lower()
        t["severity"]="P3"
        t.loc[text.str.contains("api key|credential|all shipment creation is failing"),"severity"]="P1"
        t.loc[text.str.contains("bulk upload|webhook|pickup"),"severity"]="P2"
        t["issue_key"] = text.str.replace(r"\d+","",regex=True).str.extract(
            r"(bulk upload|swiftship|shipment creation|api key|billing contact|cancellation|pickup)", expand=False
        ).fillna("other")
        agg=t.groupby("issue_key").agg(
            affected_tickets=("ticket_id","count"),
            affected_customers=("account_id","nunique"),
            high_or_critical=("severity", lambda s: int(s.isin(["P1","P2"]).sum())),
        ).reset_index()
        agg["sla_risk"]=agg["high_or_critical"]>0
        return agg.sort_values(["high_or_critical","affected_tickets"], ascending=False).to_dict("records")

    def calculate_sla(self, ticket_id, severity):
        ticket=self.ticket(ticket_id)
        if not ticket: return {"error":"Ticket not found"}
        account=self.account(ticket["account_id"])
        return {"ticket":ticket,"account":account,"severity":severity,"snapshot":self.snapshot.isoformat()}
