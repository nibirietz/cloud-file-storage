from typing import Annotated

import msgspec
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError

from server.apps.auth.constants import (
    MAX_PASSWORD_LENGTH,
    MAX_USERNAME_LENGTH,
    MIN_PASSWORD_LENGTH,
    MIN_USERNAME_LENGTH,
)


class UserRegister(msgspec.Struct):
    username: Annotated[
        str,
        msgspec.Meta(
            min_length=MIN_USERNAME_LENGTH,
            max_length=MAX_USERNAME_LENGTH,
        ),
    ]
    password: Annotated[
        str,
        msgspec.Meta(
            min_length=MIN_PASSWORD_LENGTH,
            max_length=MAX_PASSWORD_LENGTH,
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
