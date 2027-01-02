import os
import sys
from typing import Any, Callable, TypeVar
import logging
import dotenv
from sqlmodel import create_engine
from sqlalchemy import Select, Engine
from dataclasses import dataclass
from .tableRepository import TableRepository

log = logging.getLogger(__name__)

T = TypeVar('T')

class RdbAccess:
    def __init__(self):
        self.engine = None
        self.tables = {}
        self.links = {}

    def tableNames(self):
        return self.tables.keys()
    
    def linkTableNames(self):
        return self.links.keys()
    
    def connectDb(self, url: str|None = None):
        log.info(f'Connecting to database {url}')
        dotenv.load_dotenv('.env')
        if url is None:
            if 'DB_URL' in os.environ:
                url = os.environ['DB_URL']
                self.connectDb(url)
            else:
                log.error(f'DB_URL env. variable is not defined')
                sys.exit(-1)
        # connect_args = {
        #     'check_same_thread': False
        # }
        self.engine = create_engine(url)

    def addTable[TDb, TPublic, TCreate, TUpdate](self, 
                                                 tablename: str, 
                                                 tdb: type[TDb], 
                                                 tpublic: type[TPublic],
                                                 tcreate: type[TCreate]|None = None, 
                                                 tupdate: type[TUpdate]|None = None):
        if tcreate is None: tcreate = tdb
        if tupdate is None: tupdate = tdb
        self.tables[tablename] = TableRepository(tdb, tpublic, tcreate, tupdate)
        
    def getTable(self, tablename: str) -> TableRepository|None:
        table = None
        if tablename in self.tables.keys():
            table = self.tables[tablename]
        if table is None and tablename in self.links.keys():
            table = self.links[tablename]
        return table
        
    def create(self, tablename: str, keyValues: dict[str, Any]) -> Any|None:

        table = self.getTable(tablename)
        tcreate = table.TCreate
        data = None
        if table is not None:
            data = table.create(tcreate(**keyValues), engine=self.engine)
        else:
            log.warning(f'  Cannot create entry in table {tablename}, table not found')
        return data

    def get(self, tablename: str, id: int) -> Any|None:
        table = self.getTable(tablename)
        data = None
        if table is not None:
            data = table.get(id, engine=self.engine)
        else:
            log.warning(f'  Cannot get entry {id} in table {tablename}, table not found')
        return data

    def getall(self, tablename: str, 
               selectModifier: Callable[[Select[T]], Select[T]]|None = None, 
               offset: int=0, limit: int=100) -> list[Any]|None:
        table = self.getTable(tablename)
        data = None
        log.info(f'call getall: {table}')
        if table is not None:
            log.info(f'call getall: {tablename}')
            data = table.getall(self.engine, selectModifier, offset=offset, limit=limit)
        else:
            log.warning(f'  Cannot get entries in table {tablename}, table not found')
        return data

    def getone(self, tablename: str, selectModifier: Callable[[Select[T]], Select[T]]|None = None):
        table = self.getTable(tablename)
        data = None
        if table is not None:
            data = table.getone(engine=self.engine, selectModifier=selectModifier)
        else:
            log.warning(f'  Cannot get entries in table {tablename}, table not found')
        return data

    def update(self, tablename: str, id: int, keyValues: dict[str, Any]) -> Any|None:
        table = self.getTable(tablename)
        TUpdate = table.TUpdate
        data = None
        if table is not None:
            data = table.update(id, TUpdate(**keyValues), engine=self.engine)
        else:
            log.warning(f'  Cannot update entry {id} in table {tablename}, table not found')
        return data
    
    def delete(self, tablename: str, id: int):
        table = self.getTable(tablename)
        if table is not None:
            table.delete(id, engine=self.engine)
        else:
            log.warning(f'  Cannot delete entry {id} in table {tablename}, table not found')
        return 0
    