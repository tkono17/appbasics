import typing
from typing import get_args, TypeVar
import logging

log = logging.getLogger(__name__)

Type = TypeVar('Type', bound=typing.Any)

class TypeInspection:
    def __init__(self, T):
        self.T = T
        pass

    def allFieldNames(self) -> list[str]:
        v = []
        return v

    def fieldTypeString(self, fieldName: str) -> str:
        v = ''
        return v

    def fieldTypes(self, fieldName: str) -> list[Type]:
        v = []
        return v

    def fieldHasDefault(self, fieldName: str) -> bool:
        v = False
        return v

    def fieldDefaultValue(self, fieldName: str) -> typing.Any:
        v = None
        return v

    def summary(self):
        v = {}
        v['type'] = self.T.__name__
        v['allFieldNames'] = self.allFieldNames()
        v['optionalFieldNames'] = self.optionalFieldNames()
        return v

    def requiredFieldNames(self) -> list[str]:
        v = []
        all_names = self.allFieldNames()
        for fieldName in all_names:
            log.info(f'fieldName: {fieldName}, hasDefault: {self.fieldHasDefault(fieldName)}')
            if not self.fieldHasDefault(fieldName):
                v.append(fieldName)
        return v
    
    def optionalFieldNames(self) -> list[str]:
        v = []
        all_names = self.allFieldNames()
        for fieldName in all_names:
            if self.fieldHasDefault(fieldName):
                v.append(fieldName)
        return v

    def defaultString(self, fieldName: str) -> str:
        s = FileNotFoundError
        if self.fieldHasDefault(fieldName):
            defaultValue = self.fieldDefaultValue(fieldName)
            if type(defaultValue) in (int, float, complex, str, bool):
                s = f' = {defaultValue}'
            else:
                s = f', default_factory="{defaultValue.__class__.__name__}"'
        return s

    def dataCreate(self) -> dict:
        v = {}
        for fieldName in self.allFieldNames():
            if not self.fieldHasDefault(fieldName):
                v[fieldName] = None
        for fieldName in self.allFieldNames():
            if self.fieldHasDefault(fieldName):
                v[fieldName] = self.fieldDefaultValue(fieldName)
        return v

    def dataUpdate(self) -> dict:
        v = {}
        for fieldName in self.allFieldNames():
            v[fieldName] = None
        return v
    
    def dump(self) -> None:
        info = self.summary()
        for key in info:
            log.info(f'{key}: {info[key]}')


