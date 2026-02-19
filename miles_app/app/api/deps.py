from typing import Generator

# from fastapi import Depends, HTTPException, status
# from fastapi.security import OAuth2PasswordBearer
# from jose import jwt
# from pydantic import ValidationError
# from sqlalchemy.orm import Session

# from app import crud, models, schemas
from app.core.config import settings
from app.db.session import SessionLocal, SessionMw, SessionPms
from datetime import date

def get_db() -> Generator:
    try:
        db = SessionLocal()
        yield db
    finally:
        db.close()

def get_mw_db() -> Generator:
    try:
        mw_db = SessionMw()
        yield mw_db
    finally:
        mw_db.close()

def get_pms_db() -> Generator:
    try:
        pms_db = SessionPms()
        yield pms_db
    finally:
        pms_db.close()

def get_current_date():
    return date.today()

db_session = next(get_db())
mw_session = next(get_mw_db())
pms_session = next(get_pms_db())