from dmr import Query
from dmr.security import AuthenticatedHttpRequest
from dmr_dishka import FromDishka, inject_sync

from server.apps.core.views import BaseController
from server.apps.storage.schemas import ResourceGetSchema
from server.apps.storage.services import StorageService


class ResourceController(BaseController):
    request: AuthenticatedHttpRequest

    @inject_sync
    def get(
        self,
        parsed_query: Query[ResourceGetSchema],
        service: FromDishka[StorageService],
    ) -> ResourceGetSchema:
        print(parsed_query.path)
        service.get_file_data(self.request.user.id, parsed_query.path)
        return ResourceGetSchema('asdas')
