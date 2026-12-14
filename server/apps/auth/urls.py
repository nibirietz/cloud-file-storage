from dmr.routing import Router, path

from server.apps.auth.views import AuthController

router = Router(
    'auth/',
    [
        path('test/', AuthController.as_view(), name='test'),
    ],
)
