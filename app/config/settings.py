from dataclasses import dataclass
import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

@dataclass(frozen=True)
class Settings:
    root: Path = Path(__file__).resolve().parents[2]
    llm_api_key: str = os.getenv("LLM_API_KEY", "")
    llm_model: str = os.getenv("LLM_MODEL", "gpt-4o-mini")
    llm_base_url: str = os.getenv("LLM_BASE_URL", "")
    embedding_model: str = os.getenv("EMBEDDING_MODEL", "text-embedding-3-small")
    database_url: str = os.getenv("DATABASE_URL", "sqlite:///./parcelpilot.db")
    vector_db_path: Path = Path(os.getenv("VECTOR_DB_PATH", "./data/vector_store"))
    log_level: str = os.getenv("LOG_LEVEL", "INFO")
    data_dir: Path = root / "data"
    documents_dir: Path = root / "data" / "documents"
    workbook_path: Path = root / "data" / "ParcelPilot_Assessment_Data.xlsx"

settings = Settings()
