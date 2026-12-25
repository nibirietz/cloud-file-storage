from dmr.routing import Router, path

from server.apps.storage.views import DirectoryController, ResourceController

router = Router(
    'resource/',
    [
        path('', ResourceController.as_view(), name='resource'),
        path('directory/', DirectoryController.as_view(), name='directory'),
    ],
)
