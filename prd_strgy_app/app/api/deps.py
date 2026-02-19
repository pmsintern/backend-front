from typing import Generator

# from fastapi import Depends, HTTPException, status
# from fastapi.security import OAuth2PasswordBearer
# from jose import jwt
# from pydantic import ValidationError
# from sqlalchemy.orm import Session

# from app import crud, models, schemas
from app.core.config import settings
from app.db.session import SessionLocal
from datetime import date

def get_db() -> Generator:
    try:
        db = SessionLocal()
        yield db
    finally:
        db.close()

def get_current_date():
    return date.today()

db_session = next(get_db())