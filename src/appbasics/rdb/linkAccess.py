import logging

log = logging.getLogger(__name__)

class LinkAccess[TLink, TBase, TSub]:
    def __init__(self, tlink: TLink, fieldName: str, baseIdName: str, subIdName: str):
        self.TLink = type[TLink]
        self.fieldName = fieldName
        self.baseIdName = baseIdName
        self.subIdName = subIdName

    def add(self, value: Any):
        log.info(f'Set link')

    def get(self) -> Any:
        log.info(f'Get link')

class LinkItemAccess[TBase, TSub]:
    def __init__(self, linkAccess: LinkAccess, tbase: TBase, tsub: TSub):
        self.linkAccess = linkAccess
        self.TBase = type[TBase]
        self.TSub = type[TSub]

    def set(self, value: Any):
        log.info(f'Set link')
        
    def get(self) -> Any:
        log.info(f'Get link')
        return None

class LinkListAccess[TLink, TBase, TSub]:
    def __init__(self, tlink: TLink, tbase: TBase, tsub: TSub, fieldName: str):
        self.TLink = type[TLink]
        self.TBase = type[TBase]
        self.TSub = type[TSub]

    def set(self, value: list[Any]):
        log.info(f'Set link')
        
    def get(self) -> list[Any]:
        log.info(f'Get link')
        return []
