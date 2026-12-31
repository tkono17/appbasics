import logging
from typing import Optional
from sqlmodel import Session, select
from sqlalchemy import Engine
from sqlalchemy.exc import IntegrityError
from .tableRepository import TableRepository

log = logging.getLogger(__name__)


class LinkTableRepository[TDb, TPublic, TCreate, TUpdate](TableRepository):
    def __init__(self, tdb: type[TDb]):
        self.TDb = tdb
        self.TPublic = tdb
        self.TCreate = tdb
        self.TUpdate = tdb

    def create(self, data: TCreate, engine: Engine) -> TPublic | None:
        data_db = self.TDb.model_validate(data)
        with Session(engine) as session:
            log.info(f'  create {type(data_db)} {data_db}')
            if hasattr(data_db, 'createTime'):
                data_db.createTime = '2026-08-12T01:20:35'
            session.add(data_db)
            try:
                session.commit()
            except IntegrityError as e:
                log.warning(f'  create failed with exception: {e}')
                session.rollback()
                return None
            session.refresh(data_db)
            log.info(f'  created {data_db}')
        return data_db

    def get(self, ids: list[int], engine: Engine) -> TPublic|None:
        obj = None
        with Session(engine) as session:
            obj = session.get(self.TDb, ids)
            if obj is None:
                log.warning(f'  Cannot get link with ids {ids}')
        return obj
    
    def getall(self, engine: Engine, selectModifier=None, 
               offset: int = 0, limit: int = 100) -> list[TPublic]:
        statement = select(self.TDb).offset(offset).limit(limit)
        #log.info(f'statement (before modify): {statement}')
        if selectModifier is not None:
            statement = selectModifier(statement)
            #log.info(f'statement (after modify): {statement}')
        v = []
        with Session(engine) as session:
            results = session.exec(statement)
            v = list(results.all())
        return v
    
    def getone(self, engine: Engine, selectModifier=None) -> Optional[TPublic]:
        statement = select(self.TDb)
        if selectModifier is not None:
            statement = selectModifier(statement)
        x = None
        with Session(engine) as session:
            results = session.exec(statement)
            v = results.all()
            log.info(f'  results: {v}')
            x = v[0]
        return x
    
    def update(self, data: TUpdate, engine: Engine, selectModifier=None) -> TPublic|None:
        data_db = self.get(engine=engine, selectModifer=selectModifier)
        if data_db is None:
            log.warning(f'Entry not found in {self.TDb.__name__}')
            return None
        data_update = data.model_dump(exclude_unset=True)
        if hasattr(data_update, 'updateTime'):
            data_update.updateTime = '2026-08-13T11:20:35'
        data_db.sqlmodel_update(data_update)
        with Session(engine) as session:
            session.add(data_db)
            try:
                session.commit()
            except IntegrityError as e:
                log.warning(f'  update failed with exception: {e}')
                session.rollback()
                return None
            session.refresh(data_db)
        return data_db
    
    def delete(self, engine: Engine, selectModifier=None) -> Optional[int]:
        data_db = self.get(engine=engine, selectModifer=selectModifier)
        if data_db is None:
            log.warning(f'Entry id={id} not found in {self.TDb.__name__}')
            return None
        with Session(engine) as session:
            session.delete(data_db)
            session.commit()
        return 0

    def exec(self, statement, engine: Engine, offset: int=0, limit: int=100):
        v = None
        with Session(engine) as session:
            v = session.exec(statement).all()
        return v
