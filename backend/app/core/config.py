from pydantic_settings import BaseSettings
from pydantic import Field
from functools import lru_cache
from typing import List


class Settings(BaseSettings):
    # App
    app_name: str = "FasalMitra"
    environment: str = Field(default="development", description="Environment name")
    secret_key: str = Field(default="dev-secret-key-change", description="Secret for sessions and signing")
    cors_origins: List[str] = Field(default_factory=lambda: ["http://localhost:5173", "http://127.0.0.1:5173"]) 
    
    # Database
    database_url: str = Field(default="sqlite+aiosqlite:///./fasalmitra.db")

    # OAuth (Google)
    google_client_id: str | None = None
    google_client_secret: str | None = None
    oauth_redirect_base_url: str = Field(default="http://localhost:8000")

    # External services
    open_meteo_base: str = Field(default="https://api.open-meteo.com/v1/forecast")

    # AI/ML model identifiers (override to customize)
    sbert_model_name: str = Field(default="sentence-transformers/all-MiniLM-L6-v2")
    llm_model_name: str = Field(default="google/flan-t5-small")
    translate_en_to_ml: str = Field(default="Helsinki-NLP/opus-mt-en-ml")
    translate_ml_to_en: str = Field(default="Helsinki-NLP/opus-mt-ml-en")

    class Config:
        env_file = ".env"
        case_sensitive = False


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()  # type: ignore[call-arg]

