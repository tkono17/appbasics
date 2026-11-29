import typer
import logging
import importlib

from appbasics.rdb.rdbModels import RdbModels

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
    
def importModelT(modelPath: str):
    moduleName, clsName = decodeModelPath(modelPath)
    if moduleName is not None and clsName is not None:
        module = importlib.import_module(moduleName)
        if module is not None and hasattr(module, clsName):
            cls = getattr(module, clsName)
            log.info(f'  Successfully obtained model class {clsName} from {moduleName} -> {cls}')
            return cls
        else:
            log.warning(f'  Failed to import module {moduleName}')
    return None

@app.command('generate')
def createModelsFile(modelPath: str, outPath: str = './models_generated.py'):
    log.info(f'Generating models file for path: {modelPath}')
    moduleName, clsName = decodeModelPath(modelPath)
    modelT = importModelT(modelPath)
    if modelT is not None:
        modelGenerator = RdbModels(modelT)
        with open(outPath, 'w') as fout:
            fout.write(f'from sqlmodel import SQLModel, Field\n')
            fout.write(f'from {moduleName} import {clsName}\n\n')
            modelGenerator.genModelBase(fout)

def main():
    logging.basicConfig(level=logging.INFO, format='%(levelname)-8s %(message)s')
    app()

if __name__ == "__main__":
    main()
