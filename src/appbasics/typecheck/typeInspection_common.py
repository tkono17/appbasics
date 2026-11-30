from dataclasses import is_dataclass
from .typeInspection import TypeInspection
from .typeInspection_bm import TypeInspection_BaseModel, isBaseModel
from .typeInspection_dc import TypeInspection_dataclass

def getTypeInspection(obj: object | type) -> TypeInspection:
    if is_dataclass(obj):
        return TypeInspection_dataclass(obj)
    elif isBaseModel(obj):
        return TypeInspection_BaseModel(obj)
    else:
        return TypeInspection(obj)
