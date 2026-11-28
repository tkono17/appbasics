from .typeInspection import TypeInspection
from .typeInspection_bm import TypeInspection_BaseModel, isBaseModel
from .typeInspection_dc import TypeInspection_dataclass, isDataclass

def getTypeInspection(obj) -> TypeInspection:
    if isBaseModel(obj):
        return TypeInspection_BaseModel(obj)
    elif isDataclass(obj):
        return TypeInspection_dataclass(obj)
    else:
        return TypeInspection(obj)
