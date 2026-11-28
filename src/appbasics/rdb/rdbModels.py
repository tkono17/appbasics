from __future__ import annotations
from typing import TextIO
from ..typecheck import getTypeInspection

class RdbModels:
    def __init__(self, T: type):
        self.T = T
        self.inspection = getTypeInspection(self.T)
        pass

    def genModelBase(self, out: TextIO, prefix: str = '') -> type:
        requiredFields = self.inspection.requiredFieldNames()
        optionalFields = self.inspection.optionalFieldNames()
        out.write(f'{prefix}class {fieldName}:\n')
        for fieldName in requiredFields:
            typeString = self.inspection.fieldTypeString(fieldName)
            out.write(f'{prefix}  {fieldName}: Field("{fieldName}", type="{typeString}")\n')
        for fieldName in optionalFields:
            typeString = self.inspection.fieldTypeString(fieldName)
            out.write(f'{prefix}  {fieldName}: Field("{fieldName}", type="{typeString}")\n')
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
