from typing import Optional, List, TypeVar, Tuple
from sqlalchemy.orm import Session
from app.crud.base import CRUDBase
from app.models.client import ClientDetail, ClientHoldings
from app.schemas.client import  ClientDetailCreate, ClientDetailUpdate, ClientHoldingsCreate, ClientHoldingsUpdate
from app.db.base_class import Base

ModelType = TypeVar("ModelType", bound=Base)

class CRUDClientDetail(CRUDBase[ClientDetail, ClientDetailCreate, ClientDetailUpdate]):
    def get_by_ucc(self, db: Session, *, ucc: Tuple[str]) -> Optional[ClientDetail]:
        return db.query(ClientDetail).filter(ClientDetail.UCC.in_(ucc), ClientDetail.active == True)
    

class CRUDClientHoldings(CRUDBase[ClientHoldings, ClientHoldingsCreate, ClientHoldingsUpdate]):
    # def bulk_create(self, db: Session, *, holding_objs_in: List[ClientHoldingsCreate]):
    #     holding_objs = []
    #     for holding_obj in holding_objs_in:
    #         db_holding_obj = ClientHoldings(**holding_obj.dict())
    #         holding_objs.append(db_holding_obj)
    #     db.bulk_save_objects(holding_objs)
    #     db.commit()
    #     return db.query(ClientHoldings).count()

    def get_by_isin(self, db: Session, *, isin: str) ->  List[ModelType]:
        return db.query(ClientHoldings).filter(ClientHoldings.isin_code == isin, ClientHoldings.active == True).distinct(ClientHoldings.UCC)


clientdetail = CRUDClientDetail(ClientDetail)
clientholdings = CRUDClientHoldings(ClientHoldings)