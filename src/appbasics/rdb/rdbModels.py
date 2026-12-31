from __future__ import annotations
from typing import TextIO
from dataclasses import dataclass, field
import re
import logging
from ..typecheck import getTypeInspection

log = logging.getLogger(__name__)

@dataclass
class TableRelation:
    tableName1: str
    tableName2: str

    def findOtherTable(self, tableName: str) -> str | None:
        if self.tableName1 == tableName:
            return self.tableName2
        elif self.tableName2 == tableName:
            return self.tableName1
        else:
            return None

class RdbRelations:
    def __init__(self, moduleName: str):
        self.moduleName = moduleName
        self.relations: list[TableRelation] = []

    def findRelation(self, tableName1: str, tableName2: str) -> TableRelation | None:
        for rel in self.relations:
            if (rel.tableName1 == tableName1 and rel.tableName2 == tableName2) or \
               (rel.tableName1 == tableName2 and rel.tableName2 == tableName1):
                return rel
        return None

    def findRelationsForTable(self, tableName: str) -> list[TableRelation]:
        result = []
        for rel in self.relations:
            if rel.tableName1 == tableName or rel.tableName2 == tableName:
                result.append(rel)
        return result
    
    def addRelation(self, tableName1: str, tableName2: str) -> TableRelation | None:
        if self.findRelation(tableName1, tableName2) is not None:
            log.warning(f'Relation between {tableName1} and {tableName2} already exists.')
            return None
        rel = None
        if tableName1 < tableName2:
            rel = TableRelation(tableName1, tableName2)
            self.relations.append(rel)
        else:
            rel = TableRelation(tableName2, tableName1)
            self.relations.append(rel)
        return rel

class RdbModels:
    def __init__(self, T: type, moduleName: str | None = None):
        self.T = T
        self.moduleName = moduleName
        self.inspection = getTypeInspection(self.T)
        self.inspection.outputType = 'RDB'
        self.relationsTo = []
        pass

    def outputField(self, out: TextIO, fieldName: str, prefix: str = '') -> None:
        ftype = self.inspection.fieldTypeString(fieldName)
        hasDefault = self.inspection.fieldHasDefault(fieldName)
        defaultValue = self.inspection.fieldDefaultValue(fieldName) if hasDefault else None
        tvalue = type(defaultValue)

        if ftype.find('.')>=0:
            log.warning(f'  Field {fieldName} type={ftype} seems to be a class type. --> removed for RDB models')
            return None

        if not hasDefault:
            out.write(f'{prefix}  {fieldName}: {ftype} = Field(index=True)\n')
        elif defaultValue is None or tvalue in (int, float, complex, str, bool):
            out.write(f'{prefix}  {fieldName}: {ftype} = Field(default={defaultValue}, index=True)\n')
        elif tvalue in (list, dict):
            out.write(f'{prefix}  {fieldName}: {ftype} = Field(default_factory = {tvalue.__name__})\n')
        else:
            log.warning(f'  Unexpected type and default value for field {fieldName}: type={tvalue}, default={defaultValue}')
            out.write(f'{prefix}  {fieldName}\n')

    def outputFieldDb(self, out: TextIO, fieldName: str, prefix: str = '') -> None:
        ftype = self.inspection.fieldTypeString(fieldName)
        hasDefault = self.inspection.fieldHasDefault(fieldName)
        defaultValue = self.inspection.fieldDefaultValue(fieldName) if hasDefault else None
        tvalue = type(defaultValue)

        if fieldName == 'id':
            out.write(f'{prefix}  {fieldName}: {ftype} = Field(primary_key=True, default={defaultValue})\n')
        else:
            out.write(f'{prefix}  {fieldName}: {ftype} = Field(default={defaultValue})\n')

    def findModuleClassName(self, word: str):
        cls2 = None
        if self.moduleName is not None:
            idot = word.find(self.moduleName)
            if idot < 0:
                return cls2
            idot += len(self.moduleName)
            mg = re.match(r'([\w_]+)', word[idot+1:])
            if mg is None:
                log.warning(f'  Cannot find class name in {word}')
                return cls2
            cls2 = mg.group(1)
        if cls2 is not None:
            cls2.replace(self.moduleName + '.', '')
        return cls2

    def checkRelations(self):
        self.relationsTo = []
        moduleName = ''
        clsName = self.T.__name__
        idot = clsName.rfind('.')
        if idot >= 0:
            moduleName = clsName[:idot]
            clsName = clsName[idot+1:]
        #log.info(f'Check relations to other classes used in {clsName}')
        allFields = self.inspection.allFieldNames()
        for fieldName in allFields:
            words = self.inspection.fieldTypeString(fieldName).split()
            for word in words:
                cls2 = self.findModuleClassName(word)
                if cls2 is not None and cls2 not in self.relationsTo:
                    self.relationsTo.append(cls2)

    def generateModels(self, out: TextIO):
        self.genModelBase(out)
        self.genModelDb(out)
        self.genModelPublic(out)
        self.genModelCreate(out)
        self.genModelUpdate(out)
        self.checkRelations()

    def genModelBase(self, out: TextIO, prefix: str = '') -> type:
        requiredFields = self.inspection.requiredFieldNames()
        optionalFields = self.inspection.optionalFieldNames()

        out.write(f'{prefix}class {self.T.__name__}Base(SQLModel):\n')
        #out.write(f'{prefix}  # required fields\n')
        for fieldName in requiredFields:
            self.outputField(out, fieldName, prefix)
        #out.write(f'{prefix}  # optional fields\n')
        for fieldName in optionalFields:
            if fieldName == 'id':
                continue
            self.outputField(out, fieldName, prefix)
        out.write('\n')

    def genModelDb(self, out: TextIO, prefix: str = '') -> type:
        requiredFields = self.inspection.requiredFieldNames()
        optionalFields = self.inspection.optionalFieldNames()

        out.write(f'{prefix}class {self.T.__name__}({self.T.__name__}Base, table=True):\n')

        allFields = requiredFields + optionalFields
        if 'id' not in allFields:
            out.write(f'{prefix}  id: Optional[int] = Field(primary_key=True, default=None)\n')
        out.write('\n')

    def genModelPublic(self, out: TextIO, prefix: str = '') -> type:
        allFields = self.inspection.allFieldNames()
        out.write(f'{prefix}class {self.T.__name__}Public({self.T.__name__}Base):\n')
        out.write(f'{prefix}  id: int\n')
        out.write('\n')
        
    def genModelCreate(self, out: TextIO, prefix: str = '') -> type:
        out.write(f'{prefix}class {self.T.__name__}Create({self.T.__name__}Base):\n')
        out.write(f'{prefix}  pass\n')
        out.write('\n')

    def genModelUpdate(self, out: TextIO, prefix: str = '') -> type:
        requiredFields = filter(lambda x: x != 'id', self.inspection.requiredFieldNames())
        optionalFields = filter(lambda x: x != 'id', self.inspection.optionalFieldNames())

        out.write(f'{prefix}class {self.T.__name__}Update({self.T.__name__}Base):\n')
        for fieldName in requiredFields:
            ftype = self.inspection.fieldTypeString(fieldName)
            out.write(f'{prefix}  {fieldName}: {ftype}|None = None\n')
        for fieldName in optionalFields:
            ftype = self.inspection.fieldTypeString(fieldName)
            out.write(f'{prefix}  {fieldName}: {ftype}|None = None\n')
        out.write('\n')
