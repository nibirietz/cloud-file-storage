from http import HTTPStatus

from dmr import APIError, Query, ResponseSpec, modify
from dmr.errors import ErrorType
from dmr.security import AuthenticatedHttpRequest
from dmr_dishka import FromDishka, inject_sync

from server.apps.core.views import BaseController, MessageErrorModel
from server.apps.storage.exceptions import InvalidPath, ResourceNotExists
from server.apps.storage.schemas import PathSchema, ResourceSchema
from server.apps.storage.services import StorageService


class ResourceController(BaseController):
    request: AuthenticatedHttpRequest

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
        service: FromDishka[StorageService],
    ) -> ResourceSchema:
        try:
            resource_data = service.get_resource_data(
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
        return ResourceSchema('', '', 'DIRECTORY')
