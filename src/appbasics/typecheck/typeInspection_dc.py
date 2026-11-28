from dataclasses import fields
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
                v = field.default is not None or field.default_factory is not None
        return v

    def fieldDefaultValue(self, fieldName: str) -> typing.Any:
        v = None
        if self.T is None:
            pass
        elif self.fieldHasDefault(fieldName):
            field = self.T.__dataclass_fields__.get(fieldName)
            if field is not None:
                if field.default is not None:
                    v = field.default
                elif field.default_factory is not None:
                    v = field.default_factory()
        else:
            types = self.fieldTypes(fieldName)
            if len(types) > 0:
                T = types[0]
                v = T()
        return v

def isDataclass(obj):
    log.info(f'isDataclass: {dir(obj)}')
    return hasattr(obj, '__dataclass_fields__')

