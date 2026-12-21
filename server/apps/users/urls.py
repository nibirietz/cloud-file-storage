from dmr.routing import Router, path

from server.apps.users.views import UserController

router = Router(
    'user/',
    [
        path(
            'me/',
            UserController.as_view(),
            name='me',
        ),
    ],
)
