import msgspec


class ResourceGetSchema(msgspec.Struct):
    path: str
