from http import HTTPStatus

from django.contrib.auth.models import User
from dmr import APIError, Query, ResponseSpec, modify
from dmr.errors import ErrorType
from dmr.security import AuthenticatedHttpRequest
from dmr_dishka import FromDishka, inject_sync

from server.apps.core.views import BaseController, MessageErrorModel
from server.apps.storage.exceptions import InvalidPath, ResourceNotExists
from server.apps.storage.schemas import PathSchema, ResourceSchema
from server.apps.storage.services.storage_read import StorageReadService


class ResourceController(BaseController):
    request: AuthenticatedHttpRequest[User]

    @modify(
        extra_responses=[
            ResponseSpec(
                MessageErrorModel,
                status_code=HTTPStatus.NOT_FOUND,
            )
        ]
    )
    @inject_sync
    def get(
        self,
        parsed_query: Query[PathSchema],
        service: FromDishka[StorageReadService],
    ) -> ResourceSchema:
        try:
            resource_data = service.get_user_resource_data(
                self.request.user.id, parsed_query.path
            )
        except InvalidPath as exception:
            raise APIError(
                self.format_error(
                    str(exception),
                    error_type=ErrorType.user_msg,
                ),
                status_code=HTTPStatus.BAD_REQUEST,
            ) from exception
        except ResourceNotExists as exception:
            raise APIError(
                self.format_error(
                    str(exception),
                    error_type=ErrorType.user_msg,
                ),
                status_code=HTTPStatus.NOT_FOUND,
            ) from exception
        return resource_data


class DirectoryController(BaseController):
    request: AuthenticatedHttpRequest[User]

    @modify(
        extra_responses=[
            ResponseSpec(
                MessageErrorModel,
                status_code=HTTPStatus.NOT_FOUND,
            )
        ]
    )
    @inject_sync
    def get(
        self,
        parsed_query: Query[PathSchema],
        service: FromDishka[StorageReadService],
    ) -> list[ResourceSchema]:
        try:
            resources_data = service.get_directory_files(
                self.request.user.id, parsed_query.path
            )
        except InvalidPath as exception:
            raise APIError(
                self.format_error(
                    str(exception),
                    error_type=ErrorType.user_msg,
                ),
                status_code=HTTPStatus.BAD_REQUEST,
            ) from exception
        except ResourceNotExists as exception:
            raise APIError(
                self.format_error(
                    str(exception),
                    error_type=ErrorType.user_msg,
                ),
                status_code=HTTPStatus.NOT_FOUND,
            ) from exception
        return resources_data
