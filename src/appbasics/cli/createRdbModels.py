import typer
import logging
import importlib
from dataclasses import is_dataclass
from ..rdb import RdbModels, TableRelation, RdbReletions

log = logging.getLogger(__name__)

app = typer.Typer()

def decodeModelPath(modelPath: str):
    idot = modelPath.rfind(':')
    if idot >= 0:
        moduleName = modelPath[:idot]
        clsname = modelPath[idot+1:]
        return moduleName, clsname
    else:
        return None, None
    
def importModelT(moduleName: str, clsName):
    if moduleName is not None and clsName is not None:
        module = importlib.import_module(moduleName)
        if module is not None and hasattr(module, clsName):
            cls = getattr(module, clsName)
            log.info(f'  Successfully obtained model class {clsName} from {moduleName} -> {cls}')
            return cls
        else:
            log.warning(f'  Failed to import module {moduleName}')
    return None

def createCrudModels(cls, outPath: str, moduleName: str) -> list[str]:
    modelGenerator = RdbModels(cls, moduleName)
    with open(outPath, 'w') as fout:
        fout.write(f'from sqlmodel import SQLModel, Field\n')
        fout.write(f'from typing import Optional\n')
        fout.write(f'from {moduleName} import {cls.__name__}\n')
        fout.write('\n')
        modelGenerator.generateModels(fout)
    if len(modelGenerator.relationsTo) > 0:
        log.info(f'  Class {cls.__name__} uses {modelGenerator.relationsTo}')
    return modelGenerator.relationsTo

@app.command('class')
def createModels1(moduleName: str, clsName: str, outPath: str = './models_generated.py'):
    log.info(f'Generating models file for path: {modelName}')
    cls = importModelT(moduleName, clsName)
    relations = RdbReletions()
    if cls is not None:
        relationsTo = createCrudModels(cls, outPath, moduleName)
        tableName1 = cls.__name__.lower()
        for cls2 in relationsTo:
            tableName2 = cls2.lower()
            log.info(f'  Class {cls.__name__} uses {cls2} -> tables: {tableName1} -> {tableName2}') 
            rel = relations.addRelation(tableName1, tableName2)
            if rel is not None:
                log.info(f'  Added relation: {rel.tableName1} -> {rel.tableName2}')
        createRelationsFile(relations, f'{cls.__name__}_relations.py', moduleName)

@app.command('all')
def createModelsAll(moduleName: str, outputDir: str = '.'):
    log.info(f'Generating models file for path: {moduleName}')
    module = importlib.import_module(moduleName)
    clsList = []
    for dn in dir(module):
        x = getattr(module, dn)
        if is_dataclass(x):
            log.info(f'  Dataclass : {x}')
            clsList.append(x)
    for cls in clsList:
        createCrudModels(cls, f'{cls.__name__}.py', moduleName)
    pass

def main():
    logging.basicConfig(level=logging.INFO, format='%(levelname)-8s %(message)s')
    app()

if __name__ == "__main__":
    main()
