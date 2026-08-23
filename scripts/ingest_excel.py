import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.config.settings import settings
from app.data.workbook import OperationalData
d=OperationalData(settings.workbook_path)
print("Sheets loaded: accounts=%d orders=%d tickets=%d" % (len(d.accounts),len(d.orders),len(d.tickets)))
print("Dataset snapshot:",d.snapshot)
