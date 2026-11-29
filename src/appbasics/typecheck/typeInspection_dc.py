from dataclasses import fields, MISSING
import inspect
import logging

from .typeInspection import TypeInspection

log = logging.getLogger(__name__)

class TypeInspection_dataclass(TypeInspection):
    def __init__(self, T):
        super().__init__(T)
        pass

    def allFieldNames(self) -> list[str]:
        v = []
        if self.T is None:
            pass
        else:
            v = list(self.T.__dataclass_fields__.keys())
        return v

    def fieldTypeString(self, fieldName: str) -> str:
        s = ''
        if self.T is None:
            pass
        else:
            field = self.T.__dataclass_fields__.get(fieldName)
            if field is not None:
                s = field.type
                if s in (int, float, complex, str, bool):
                    s = s.__name__
                    print(f'  {fieldName} is a simple type --> s={s}')
                else:
                    s = str(s)
                    print(f'  {fieldName} is not a simple type -> s={s}')
        return s
    
    def fieldTypes(self, fieldName: str) -> list[Type]:
        v = []
        if self.T is None:
            pass
        else:
            field = self.T.model_fields.get(fieldName)
            if field is not None:
                v = get_args(field.annotation)
        return v

    def fieldHasDefault(self, fieldName: str) -> bool:
        v = False
        if self.T is None:
            pass
        else:
            field = self.T.__dataclass_fields__.get(fieldName)
            if field is not None:
                #log.info(f'  fieldName={fieldName}, {field}')
                v = field.default != MISSING or field.default_factory != MISSING
        return v

    def fieldDefaultValue(self, fieldName: str) -> typing.Any:
        v = None
        if self.T is None:
            pass
        elif self.fieldHasDefault(fieldName):
            field = self.T.__dataclass_fields__.get(fieldName)
            if field is not None:
                if field.default != MISSING:
                    v = field.default
                elif field.default_factory != MISSING:
                    v = field.default_factory()
        else:
            types = self.fieldTypes(fieldName)
            if len(types) > 0:
                T = types[0]
                v = T()
        return v

def isDataclass(obj : object | type) -> bool:
    log.info(f'isDataclass: obj={obj}, cls={obj.__class__} members={dir(obj)}')
    ann = inspect.get_annotations(obj)
    log.info(f'  ann={ann}')
    return hasattr(obj, '__dataclass_fields__')
