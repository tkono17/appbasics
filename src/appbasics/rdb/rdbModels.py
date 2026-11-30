from __future__ import annotations
from typing import TextIO
import logging
from ..typecheck import getTypeInspection

log = logging.getLogger(__name__)

class RdbModels:
    def __init__(self, T: type):
        self.T = T
        self.inspection = getTypeInspection(self.T)
        pass

    def outputField(self, out: TextIO, fieldName: str, prefix: str = '') -> None:
        log.info(f'  Output field {fieldName}')
        ftype = self.inspection.fieldTypeString(fieldName)
        hasDefault = self.inspection.fieldHasDefault(fieldName)
        defaultValue = self.inspection.fieldDefaultValue(fieldName) if hasDefault else None
        tvalue = type(defaultValue)
        log.info(f'  Output field, type and default value for field {fieldName}: type={tvalue}, default={defaultValue}')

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

    def genModelBase(self, out: TextIO, prefix: str = '') -> type:
        requiredFields = self.inspection.requiredFieldNames()
        optionalFields = self.inspection.optionalFieldNames()

        log.info(f'  Model fields: {requiredFields}, {optionalFields}')
        out.write(f'{prefix}class {self.T.__name__}Base(SQLModel):\n')
        
        out.write(f'{prefix}  # required fields\n')
        for fieldName in requiredFields:
            self.outputField(out, fieldName, prefix)
        
        out.write(f'{prefix}  # optional fields\n')
        for fieldName in optionalFields:
            if fieldName == 'id':
                continue
            self.outputField(out, fieldName, prefix)
        out.write('\n')

    def genModelDb(self, out: TextIO, prefix: str = '') -> type:
        requiredFields = self.inspection.requiredFieldNames()
        optionalFields = self.inspection.optionalFieldNames()

        log.info(f'  Model fields: {requiredFields}, {optionalFields}')
        out.write(f'{prefix}class {self.T.__name__}({self.T.__name__}Base, table=True):\n')

        allFields = requiredFields + optionalFields
        if 'id' in allFields:
            out.write(f'{prefix}  id: Optional[int] = Field(primary_key=True, default=None)\n')
        out.write('\n')

    def genModelPublic(self, out: TextIO, prefix: str = '') -> type:
        allFields = self.inspection.allFieldNames()
        out.write(f'{prefix}class {self.T.__name__}Public({self.T.__name__}Base):\n')
        out.write(f'{prefix}  id: int\n')
        out.write('\n')
        
    def genModelCreate(self, out: TextIO, prefix: str = '') -> type:
        requiredFields = self.inspection.requiredFieldNames()
        optionalFields = self.inspection.optionalFieldNames()

        log.info(f'  Model fields: {requiredFields}, {optionalFields}')
        out.write(f'{prefix}class {self.T.__name__}Create({self.T.__name__}Base):\n')
        out.write(f'{prefix}  pass\n')
        out.write('\n')

    def genModelUpdate(self, out: TextIO, prefix: str = '') -> type:
        requiredFields = filter(lambda x: x != 'id', self.inspection.requiredFieldNames())
        optionalFields = filter(lambda x: x != 'id', self.inspection.optionalFieldNames())

        out.write(f'{prefix}class {self.T.__name__}Update({self.T.__name__}Base):\n')
        for fieldName in requiredFields:
            ftype = self.inspection.fieldTypeString(fieldName)
            out.write(f'{prefix}  {fieldName}: Optional[{ftype}] = None\n')
        for fieldName in optionalFields:
            ftype = self.inspection.fieldTypeString(fieldName)
            out.write(f'{prefix}  {fieldName}: {ftype} = None\n')
        out.write('\n')
