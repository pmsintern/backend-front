from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.config import settings
from urllib import parse

engine = create_engine(
    settings.SQLALCHEMY_DATABASE_URI
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

##### MWIntegra_Live connection #####
MW_SQLALCHEMY_DATABASE_URI = settings.SQLALCHEMY_DB_URL.format(engine = settings.MS_DB_ENGINE, user = settings.MILES_DB_USER, \
                                                               passwd = parse.quote_plus(settings.MILES_DB_PASSWORD),host = settings.MILES_DB_HOST, \
                                                                port = settings.MILES_DB_PORT,db =settings.MW_DB_NAME)
mw_engine = create_engine(MW_SQLALCHEMY_DATABASE_URI)
SessionMw = sessionmaker(autocommit=False, autoflush=False, bind=mw_engine)

##### PMSIntegra_Live connection #####
PMS_SQLALCHEMY_DATABASE_URI = settings.SQLALCHEMY_DB_URL.format(engine = settings.MS_DB_ENGINE, user = settings.MILES_DB_USER, \
                                                               passwd = parse.quote_plus(settings.MILES_DB_PASSWORD),host = settings.MILES_DB_HOST, \
                                                                port = settings.MILES_DB_PORT,db =settings.PMS_DB_NAME)
pms_engine = create_engine(PMS_SQLALCHEMY_DATABASE_URI)
SessionPms = sessionmaker(autocommit=False, autoflush=False, bind=pms_engine)

