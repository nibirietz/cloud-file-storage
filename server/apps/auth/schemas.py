import msgspec
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError


class UserRegister(msgspec.Struct):
    username: str
    password: str

    def __post_init__(self):
        try:
            validate_password(password=self.password)
        except ValidationError as exc:
            raise ValueError('. '.join(exc.messages)) from exc
        if self.username == self.password:
            raise ValueError('Username and password must be different.')


class UserResponse(msgspec.Struct):
    username: str
