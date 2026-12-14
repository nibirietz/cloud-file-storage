from http import HTTPStatus

from django.contrib.auth import login
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from dmr import APIError, ResponseSpec, modify
from dmr.errors import ErrorType
from dmr.plugins.msgspec import BodyMsgspec, MsgspecSerializer
from dmr.security.django_session.views import (
    DjangoSessionPayload,
    DjangoSessionSyncController,
)
from typing_extensions import override

from server.apps.auth.schemas import UserRegister, UserResponse
from server.apps.auth.services import AuthError, RegistrationService
from server.apps.core.views import BaseController, MessageErrorModel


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


class RegistrationController(BaseController):
    auth = None
    service: RegistrationService = RegistrationService()

    @modify(
        extra_responses=[
            ResponseSpec(
                MessageErrorModel,
                status_code=HTTPStatus.CONFLICT,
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
                self.format_error(
                    str(exc),
                    error_type=ErrorType.user_msg,
                ),
                status_code=HTTPStatus.CONFLICT,
            ) from exc
        except ValueError as exc:
            raise APIError(
                self.format_error(
                    str(exc),
                    error_type=ErrorType.user_msg,
                ),
                status_code=HTTPStatus.BAD_REQUEST,
            ) from exc
        login(self.request, user)
        return UserResponse(user.username)
