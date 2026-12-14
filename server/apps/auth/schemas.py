import msgspec


class UserRegister(msgspec.Struct):
    username: str
    password: str


class UserResponse(msgspec.Struct):
    username: str
