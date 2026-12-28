import msgspec
from dmr.security import AuthenticatedHttpRequest

from server.apps.core.views import BaseController


class UserInfoResponse(msgspec.Struct):
    username: str


class UserController(BaseController):
    request: AuthenticatedHttpRequest

    def get(self) -> UserInfoResponse:
        user = self.request.user
        return UserInfoResponse(username=user.username)
