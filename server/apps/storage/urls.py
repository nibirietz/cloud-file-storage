from dmr.routing import Router, path

from server.apps.storage.views import DirectoryController, ResourceController

resource_router = Router(
    'resource/',
    [
        path('', ResourceController.as_view(), name='data'),
    ],
)
directory_router = Router(
    'directory/',
    [
        path('', DirectoryController.as_view(), name='data'),
    ],
)
