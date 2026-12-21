from http import HTTPStatus

import msgspec
from django.contrib.auth.models import User
from dmr import APIError

from server.apps.core.views import BaseController


class UserInfoResponse(msgspec.Struct):
    username: str


class UserController(BaseController):
    def get(self) -> UserInfoResponse:
        user = self.request.user
        if isinstance(user, User):
            print(user.id)
            return UserInfoResponse(username=user.username)
        else:
            # code in unreachable, dmr catch not auth user
            raise APIError(
                self.format_error("User isn't auth."),
                status_code=HTTPStatus.UNAUTHORIZED,
            )
