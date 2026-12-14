from http import HTTPStatus
from typing import TypedDict

from django.contrib.auth import login
from django.contrib.auth.models import User
from dmr import APIError, Controller, ResponseSpec, modify
from dmr.plugins.msgspec import BodyMsgspec, MsgspecSerializer
from dmr.security.django_session.views import (
    DjangoSessionPayload,
    DjangoSessionSyncController,
)
from typing_extensions import override

from server.apps.auth.schemas import UserRegister, UserResponse
from server.apps.auth.services import AuthError, RegistrationService


class ErrorMessage(TypedDict):
    message: str


class SessionController(
    DjangoSessionSyncController[
        MsgspecSerializer,
        DjangoSessionPayload,
        UserResponse,
    ]
):
    @override
    def convert_auth_payload(
        self,
        payload: DjangoSessionPayload,
    ) -> DjangoSessionPayload:
        return payload

    @override
    def make_api_response(self) -> UserResponse:
        if isinstance(self.request.user, User):
            return UserResponse(username=self.request.user.username)
        else:
            return UserResponse(username='anonymous')


class RegistrationController(Controller[MsgspecSerializer]):
    auth = None
    service: RegistrationService = RegistrationService()

    @modify(
        extra_responses=[
            ResponseSpec(
                status_code=HTTPStatus.CONFLICT,
                return_type=dict[str, str],
            )
        ]
    )
    def post(self, parsed_body: BodyMsgspec[UserRegister]) -> UserResponse:
        try:
            user = self.service.register(
                username=parsed_body.username,
                password=parsed_body.password,
            )
        except AuthError as exc:
            raise APIError(
                ErrorMessage(message=str(exc)), status_code=HTTPStatus.CONFLICT
            ) from exc
        login(self.request, user)
        return UserResponse(user.username)
