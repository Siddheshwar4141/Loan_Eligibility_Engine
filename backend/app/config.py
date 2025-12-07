from pydantic import BaseSettings
from typing import List

class Settings(BaseSettings):
    DATABASE_URL: str = "postgresql+psycopg2://loan_user:loan_password@localhost:5432/loan_engine"
    N8N_MATCHING_WEBHOOK_URL: str = ""
    CORS_ALLOW_ORIGINS: List[str] = ["*"]

    class Config:
        env_file = ".env"

settings = Settings()
