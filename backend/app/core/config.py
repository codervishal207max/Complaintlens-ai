from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

ROOT = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "ComplaintLens AI"
    database_url: str = "sqlite:///./complaintlens.db"
    cors_origins: str = "http://localhost:5173"
    embedding_backend: str = "auto"  # auto | sentence-transformers | tfidf
    llm_provider: str = "gemini"
    gemini_api_key: str = ""
    gemini_model: str = "gemini-2.0-flash"
    firebase_service_account_json: str = ""
    firebase_admin_uids: str = ""
    llm_timeout_seconds: float = 20.0
    llm_max_retries: int = 3
    similarity_threshold: float = 0.55
    min_cluster_size: int = 5
    max_upload_mb: int = 10
    max_upload_rows: int = 20000
    demo_dataset_path: str = str(ROOT / "dataset" / "raw" / "synthetic_grievances.csv")
    geo_dir: str = str(ROOT / "dataset" / "geo")
    eval_dataset_path: str = str(ROOT / "dataset" / "evaluation" / "labeled_test_data.csv")

    @property
    def cors_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]

    @property
    def firebase_admin_uid_set(self) -> set[str]:
        return {uid.strip() for uid in self.firebase_admin_uids.split(",") if uid.strip()}

    @property
    def sqlalchemy_url(self) -> str:
        u = self.database_url
        if u.startswith("postgres://"):
            u = u.replace("postgres://", "postgresql+psycopg2://", 1)
        elif u.startswith("postgresql://"):
            u = u.replace("postgresql://", "postgresql+psycopg2://", 1)
        return u


@lru_cache
def get_settings() -> Settings:
    return Settings()
