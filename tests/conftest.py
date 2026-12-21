import random
from typing import final

from django.contrib.auth.models import User
from faker import Faker
from polyfactory import Use
from polyfactory.factories.msgspec_factory import MsgspecFactory

from server.apps.auth.constants import MAX_PASSWORD_LENGTH, MIN_PASSWORD_LENGTH
from server.apps.auth.schemas import UserRegister

fake = Faker()


def valid_password() -> str:
    length = random.randint(MIN_PASSWORD_LENGTH, MAX_PASSWORD_LENGTH)  # noqa: S311
    base = fake.password(length=length, special_chars=False)
    chars = list(base + random.choice('@$!%*?&'))  # noqa: S311
    random.shuffle(chars)
    return ''.join(chars)


@final
class UserRegisterFactory(MsgspecFactory[UserRegister]):
    __check_model__ = True
    password = Use(valid_password)


def create_user() -> UserRegister:
    user = UserRegisterFactory.build()
    User.objects.create_user(username=user.username, password=user.password)
    return user
