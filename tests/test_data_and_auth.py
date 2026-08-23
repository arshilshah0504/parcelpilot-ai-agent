from pathlib import Path
from app.config.settings import settings
from app.data.workbook import OperationalData
from app.auth.rbac import authorize_account
from app.models.schemas import UserContext

def test_excel_snapshot_and_sheets():
    d=OperationalData(settings.workbook_path)
    assert len(d.accounts)==4 and len(d.orders)==6 and len(d.tickets)==7
    assert "2026-08-16" in d.snapshot.isoformat()

def test_scope_blocks_cross_customer():
    u=UserContext(user_id="u",role="support_agent",account_scope=["ACCT-001"])
    assert authorize_account(u,"ACCT-001")
    assert not authorize_account(u,"ACCT-002")
