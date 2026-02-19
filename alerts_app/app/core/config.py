from typing import Any, Dict, List, Optional, Union
from pydantic import AnyHttpUrl, BaseSettings, EmailStr, HttpUrl, PostgresDsn, validator

import os


# PROJECT_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))))
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))



class Settings(BaseSettings):
    API_V1_STR: str = "/api/v1"
    PROJECT_NAME: str = "Alerts App"
    BACKEND_CORS_ORIGINS: List[AnyHttpUrl] = []
    TAGS_METADATA: List[Dict[str, str]] =  []
    DB_ENGINE: str = os.environ.get("DB_ENGINE")
    DB_ENGINE_LIB: str = os.environ.get("DB_ENGINE_LIB")
    ROOT_DB_USER: str = os.environ.get("ROOT_DB_USER")
    ROOT_DB_PASSWORD: str = os.environ.get("ROOT_DB_PASSWORD")
    DB_USER: str = os.environ.get("DB_USER")
    DB_PASSWORD: str = os.environ.get("DB_PASSWORD")
    DB_HOST: str = os.environ.get("DB_HOST")
    DB_PORT: str = os.environ.get("DB_PORT")
    DB_NAME: str = os.environ.get("DB_NAME")
    SQLALCHEMY_DATABASE_URI: Optional[PostgresDsn] = None
    TELEGRAM_API: str = str(os.environ.get("TELEGRAM_API"))
    TELEGRAM_PMS_BOT_TOKEN: str = os.environ.get("TELEGRAM_PMS_BOT_TOKEN")
    GUPSHUP_API: str = os.environ.get("GUPSHUP_API")
    GUPSHUP_PASSWORD: str = os.environ.get("GUPSHUP_PASSWORD")
    GUPSHUP_OPT_IN_QUERY_STR: str = os.environ.get("GUPSHUP_OPT_IN_QUERY_STR")
    GUPSHUP_MSG_QUERY_STR: str = os.environ.get("GUPSHUP_MSG_QUERY_STR")
    TEST: str = os.environ.get("TEST")

    @validator("SQLALCHEMY_DATABASE_URI", pre=True)
    def assemble_db_connection(cls, v: Optional[str], values: Dict[str, Any]) -> Any:
        if isinstance(v, str):
            return v
        return PostgresDsn.build(
            scheme=values.get("DB_ENGINE"),
            user=values.get("DB_USER"),
            password=values.get("DB_PASSWORD"),
            host=values.get("DB_HOST") + ":" + values.get("DB_PORT"),
            path=f"/{values.get('DB_NAME') or ''}",
        )
    

    class Config:
        env_file = os.path.join(BASE_DIR, ".env")


settings = Settings()
