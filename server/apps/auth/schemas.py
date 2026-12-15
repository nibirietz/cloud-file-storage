from typing import Annotated

import msgspec
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError


class UserRegister(msgspec.Struct):
    username: Annotated[
        str,
        msgspec.Meta(
            min_length=2,
            max_length=32,
        ),
    ]
    password: Annotated[
        str,
        msgspec.Meta(
            min_length=8,
            max_length=64,
            pattern=r'^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[@$!%*?&])[A-Za-z\d@$!%*?&]{10,}$',
        ),
    ]

    def __post_init__(self):
        try:
            validate_password(password=self.password)
        except ValidationError as exc:
            raise ValueError('. '.join(exc.messages)) from exc
        if self.username == self.password:
            raise ValueError('Username and password must be different.')


class UserResponse(msgspec.Struct):
    username: str
