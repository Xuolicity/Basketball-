from functools import lru_cache
from pathlib import Path
from typing import Optional

from dotenv import load_dotenv
from pydantic import Field
from pydantic import ConfigDict
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    database_url: str = Field(default="sqlite:///./data/hooplens.db", alias="DATABASE_URL")
    model_enabled: bool = Field(default=True, alias="MODEL_ENABLED")
    model_provider: str = Field(default="deepseek", alias="MODEL_PROVIDER")
    model_base_url: str = Field(default="https://api.deepseek.com", alias="MODEL_BASE_URL")
    model_name: str = Field(default="deepseek-v4-flash", alias="MODEL_NAME")
    model_api_key: Optional[str] = Field(default=None, alias="MODEL_API_KEY")
    model_timeout_seconds: float = Field(default=45.0, alias="MODEL_TIMEOUT_SECONDS")
    model_config = ConfigDict(env_file=".env", extra="ignore")


@lru_cache
def get_settings() -> Settings:
    load_dotenv()
    settings = Settings()
    if settings.database_url.startswith("sqlite:///./"):
        db_path = settings.database_url.replace("sqlite:///./", "", 1)
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)
    return settings
