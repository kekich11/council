from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict
from functools import cache


BASE_DIR = Path(__file__).resolve().parent.parent

class Settings(BaseSettings):
    chat_model_api_key: str
    chat_model: str = "gpt-6-luna"
    embedding_model: str = "text-embedding-3-small"
    embedding_dimensions: int = 512
    database_url: str
    max_distance: float = 0.25

    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env",
        case_sensitive=False,
        extra="ignore"
    )


settings = Settings()