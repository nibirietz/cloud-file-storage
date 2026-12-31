from typing import Literal
from urllib.parse import unquote

import msgspec


class PathSchema(msgspec.Struct):
    path: str = '/'

    # TODO: read about unquote
    # def __post_init__(self):
    #     self.path = unquote(self.path)


class ResourceSchema(msgspec.Struct, omit_defaults=True):
    path: str
    name: str
    type: Literal['FILE'] | Literal['DIRECTORY']
    size: int | None = None
