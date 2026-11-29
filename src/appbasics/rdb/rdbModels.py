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

    def genModelBase(self, out: TextIO, prefix: str = '') -> type:
        requiredFields = self.inspection.requiredFieldNames()
        optionalFields = self.inspection.optionalFieldNames()

        out.write(f'{prefix}class {self.T.__name__}(SQLModel):\n')
        
        out.write(f'{prefix}  # required fields\n')
        for fieldName in requiredFields:
            typeString = self.inspection.fieldTypeString(fieldName)
            out.write(f'{prefix}  {fieldName}: {typeString}\n')
        
        out.write(f'{prefix}  # optional fields\n')
        for fieldName in optionalFields:
            if fieldName == 'id':
                continue

            typeString = self.inspection.fieldTypeString(fieldName)
            defaultValue = self.inspection.fieldDefaultValue(fieldName)
            tvalue = type(defaultValue)
            
            if defaultValue is None or tvalue in (int, float, complex, str, bool):
                out.write(f'{prefix}  {fieldName}: {typeString} = {defaultValue}\n')
            elif tvalue == list:
                out.write(f'{prefix}  {fieldName}: Field(type={typeString}, default_factory = list\n')
            elif tvalue == dict:
                out.write(f'{prefix}  {fieldName}: Field(type={typeString}, default_factory = dict\n')
            else:
                log.warning(f'  Unexpected type and default value for field {fieldName}: type={type(defaultValue)}, default={defaultValue}')
        out.write('\n')

    def genModelCreate(self, out: TextIO, prefix: str = '') -> type:
        requiredFields = self.inspection.requiredFieldNames()
        optionalFields = self.inspection.optionalFieldNames()
        out.write(f'{prefix}class {fieldName}:\n')
        for fieldName in requiredFields:
            typeString = self.inspection.fieldTypeString(fieldName)
            out.write(f'{prefix}  {fieldName}: {typeString}\n')
        for fieldName in optionalFields:
            typeString = self.inspection.fieldTypeString(fieldName)
            out.write(f'{prefix}  {fieldName}: {typeString}\n')
        out.write('\n')
        pass

    def genModelDb(self, out: TextIO) -> type:
        pass

    def genModelPublic(self, out: TextIO) -> type:
        pass

    def genModelUpdate(self, out: TextIO) -> type:
        pass
