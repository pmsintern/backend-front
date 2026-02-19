from .derivative import SymTypeMaster, InstrTypeMaster, OptTypeMaster, DerivativeInstrDaily, DerivativeOpt, DerivativeDailyBhav
from .equity import ExgTypeMaster, SeriesTypeMaster, EquitySymDaily, EquityExgAndSer, EquityDailyBhav


# from typing import Any, Dict, Generic, List, Optional, Type, TypeVar, Union
# import sqlalchemy
# from pydantic import BaseModel
# from sqlalchemy.orm import Session
# from app.db.base_class import Base
# from sqlalchemy.exc import OperationalError
# from app.db.session import engine, SessionLocal

# session = SessionLocal()

# ModelType = TypeVar("ModelType", bound=Base)
# CreateSchemaType = TypeVar("CreateSchemaType", bound=BaseModel)
# UpdateSchemaType = TypeVar("UpdateSchemaType", bound=BaseModel)

# class TableExists():
#     def is_exists(self, engine, table_name)-> bool:
#         inspector = sqlalchemy.inspect(engine)
#         exists = inspector.has_table(table_name)
#         print('Table "{}" exists: {}'.format(table_name, exists))
#         return exists
    
#     def is_empty(self, session: Session, model) -> bool:
#         row_count = session.query(model).count()
#         print(f"{model.__tablename__} has {row_count} rows.")
#         return row_count


# class MasterBase():
#     def __init__(self,  engine, session: Session, table_exists: TableExists, model: Type[ModelType]):
#         self.engine = engine
#         self.session = session
#         self.model = model
#         self.table_exists = table_exists
#         self.exists = table_exists.is_exists(engine= self.engine, table_name= self.model.__tablename__)

#     def get_by_field(self, kwargs) -> Optional[ModelType]:
#         return self.session.query(self.model).filter_by(**kwargs).first()

#     def create(self, **kwargs) -> ModelType:
#         if not self.exists:
#             print(f"{self.model.__tablename__} if not exists loop")
#         rows = opt_mst.table_exists.is_empty(session= session, model= self.model)
#         key = list(kwargs.keys())[0]
#         vals = kwargs[key]
#         if rows < len(vals):
#             db_obj_list = list()
#             for val in vals:
#                 instance = self.get_by_field({key: val})
#                 if instance:
#                     print(f"{key} = {val} this entry already exists in Master Table.")
#                     # return instance
#                 else:
#                     field = {key: val}
#                     db_obj_list.append(self.model(**field))
#             if db_obj_list:
#                 self.session.add_all(db_obj_list)
#                 self.session.commit()
#                 print("Master data created.")
#         else:
#             print("Master data already exists.")

# ##### Derivaties master creation 
# from . import derivative as der_models

# # MasterOption(MasterBase)
# opt_mst = MasterBase(engine=engine, session=session, table_exists=TableExists(), model=der_models.OptTypeMaster)
# opt_mst_query = ["CE", "PE"]
# # empty, rows = opt_mst.table_exists.is_empty(session= session, model= der_models.OptTypeMaster)
# opt_mst.create(opt_typ= opt_mst_query)
# # opt_mst.create(opt_typ= "PE")
