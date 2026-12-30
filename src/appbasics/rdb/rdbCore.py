import logging
from sqlalchemy import Engine

log = logging.getLogger(__name__)

dbEngine: Engine | None = None

def setEngine(engine: Engine):
    global dbEngine
    dbEngine = engine

def getEngine() -> Engine | None:
    global dbEngine
    return dbEngine
