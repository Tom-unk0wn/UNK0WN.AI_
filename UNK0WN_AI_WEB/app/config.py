from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore", case_sensitive=False)
    app_name: str = "UNK0WN.AI"
    secret_key: str = "replace-this-with-a-long-random-secret"
    database_url: str = "sqlite:///./data/unk0wn.db"
    openai_api_key: str = ""
    openai_chat_model: str = ""
    openai_image_model: str = "gpt-image-1"
    openai_reasoning_effort: str = "medium"
    max_upload_mb: int = 12
    upload_dir: Path = Path("./data/uploads")
    allow_registration: bool = True
    cors_origins: str = "http://127.0.0.1:8000,http://localhost:8000"
    admin_email: str = ""
    rate_limit_per_minute: int = 30
    code_execution_enabled: bool = False
    sandbox_image: str = "python:3.12-alpine"
    sandbox_timeout_seconds: int = 6

settings = Settings()
Path("./data").mkdir(parents=True, exist_ok=True)
settings.upload_dir.mkdir(parents=True, exist_ok=True)
