from .typeInspection import TypeInspection
from .typeInspection_bm import TypeInspection_BaseModel, isBaseModel
from .typeInspection_dc import TypeInspection_dataclass, isDataclass

def getTypeInspection(obj: object | type) -> TypeInspection:
    if isDataclass(obj):
        return TypeInspection_dataclass(obj)
    elif isBaseModel(obj):
        return TypeInspection_BaseModel(obj)
    else:
        return TypeInspection(obj)
