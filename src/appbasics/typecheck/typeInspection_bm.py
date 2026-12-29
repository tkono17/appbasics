from pydantic import BaseModel
import logging
import typing, MISSING
from .typeInspection import Type, TypeInspection

log = logging.getLogger(__name__)


class TypeInspection_BaseModel(TypeInspection):
    def __init__(self, T):
        super().__init__(T)
        pass

    def allFieldNames(self) -> list[str]:
        v = []
        if self.T is None:
            pass
        else:
            v = list(self.T.model_fields.keys())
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
        log.info(f'  fieldHasDefault in TypeInspection_bm')
        v = False
        if self.T is None:
            pass
        else:
            field = self.T.model_fields.get(fieldName)
            if field is not None:
                v = field.default is not MISSING or field.default_factory is not MISSING
        log.info(f'  field {fieldName} v={v}')
        return v

    def fieldDefaultValue(self, fieldName: str) -> typing.Any:
        v = None
        if self.T is None:
            pass
        elif self.fieldHasDefault(fieldName):
            field = self.T.model_fields.get(fieldName)
            if field is not None:
                if field.default is not MISSING:
                    v = field.default
                elif field.default_factory is not MISSING:
                    v = field.default_factory()
        else:
            types = self.fieldTypes(fieldName)
            if len(types) > 0:
                T = types[0]
                v = T()
        return v

def isBaseModel(obj):
    return issubclass(obj, BaseModel)
