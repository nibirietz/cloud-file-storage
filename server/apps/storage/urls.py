from dmr.routing import Router, path

from server.apps.storage.views import ResourceController

router = Router(
    'resource/', [path('', ResourceController.as_view(), name='get_resource')]
)
