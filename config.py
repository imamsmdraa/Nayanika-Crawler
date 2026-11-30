import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")


@dataclass(frozen=True, slots=True)
class Settings:
    app_name: str
    app_env: str
    database_url: str
    crawler_api_key: str
    admin_api_key: str
    batch_size: int


def get_settings() -> Settings:
    return Settings(
        app_name=os.getenv("APP_NAME", "IndoWeb Hunter"),
        app_env=os.getenv("APP_ENV", "development"),
        database_url=os.getenv(
            "DATABASE_URL",
            "postgresql+psycopg://indoweb:change-me@127.0.0.1:5432/indoweb_hunter",
        ),
        crawler_api_key=os.getenv("CRAWLER_API_KEY", ""),
        admin_api_key=os.getenv("ADMIN_API_KEY", ""),
        batch_size=int(os.getenv("BATCH_SIZE", "1000")),
    )
