import msgspec


class UserInput(msgspec.Struct):
    username: str
    password: str


class UserOutput(msgspec.Struct):
    username: str
