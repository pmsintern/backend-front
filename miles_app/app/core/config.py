from typing import Any, Dict, List, Optional, Union
from pydantic import AnyHttpUrl, BaseSettings, EmailStr, HttpUrl, PostgresDsn, validator

import os


# PROJECT_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))))
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))



class Settings(BaseSettings):
    API_V1_STR: str = "/api/v1"
    PROJECT_NAME: str = "Miles App"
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
    SQLALCHEMY_DB_URL: str = os.environ.get("SQLALCHEMY_DB_URL")
    SQLALCHEMY_DATABASE_URI: Optional[PostgresDsn] = None
    MS_DB_ENGINE: str = os.environ.get("MS_DB_ENGINE")
    MILES_DB_USER: str = os.environ.get("MILES_DB_USER")
    MILES_DB_PASSWORD: str = os.environ.get("MILES_DB_PASSWORD")
    MILES_DB_HOST: str = os.environ.get("MILES_DB_HOST")
    MILES_DB_PORT: str = os.environ.get("MILES_DB_PORT")
    MW_DB_NAME: str = os.environ.get("MW_DB_NAME")
    PMS_DB_NAME: str = os.environ.get("PMS_DB_NAME")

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
