import typer
import logging
import importlib
from dataclasses import is_dataclass
from ..rdb import RdbModels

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

def createModelsForClass(cls, outPath: str) -> list[str]:
    modelGenerator = RdbModels(cls)
    with open(outPath, 'w') as fout:
        fout.write(f'from sqlmodel import SQLModel, Field\n')
        fout.write(f'from typing import Optional\n')
        fout.write('\n')
        modelGenerator.genModelBase(fout)
        modelGenerator.genModelDb(fout)
        modelGenerator.genModelPublic(fout)
        modelGenerator.genModelCreate(fout)
        modelGenerator.genModelUpdate(fout)
    return []

@app.command('class')
def createModels1(moduleName: str, clsName: str, outPath: str = './models_generated.py'):
    log.info(f'Generating models file for path: {modelPath}')
    cls = importModelT(modelName, clsName)
    if cls is not None:
        createModelsForClass(cls, outPath)

@app.command('all')
def createModelsAll(modulePath: str, outputDir: str = '.'):
    log.info(f'Generating models file for path: {modulePath}')
    module = importlib.import_module(modulePath)
    clsList = []
    for dn in dir(module):
        x = getattr(module, dn)
        if is_dataclass(x):
            log.info(f'  Dataclass : {x}')
            clsList.append(x)
    for cls in clsList:
        createModelsForClass(cls, f'{cls.__name__}.py')
    pass

def main():
    logging.basicConfig(level=logging.INFO, format='%(levelname)-8s %(message)s')
    app()

if __name__ == "__main__":
    main()
