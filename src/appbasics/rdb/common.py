from sqlalchemy import Engine

dbEngine: Engine|None = None

def setEngine(engine: Engine):
    global dbEngine
    dbEngine = engine

def getEngine() -> Engine:
    global dbEngine
    return dbEngine
