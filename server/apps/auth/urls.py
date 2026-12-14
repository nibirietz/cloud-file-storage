from dmr.plugins.msgspec import MsgspecSerializer
from dmr.routing import Router, path

from server.apps.auth.views import (
    RegistrationController,
    SessionController,
)

router = Router(
    'auth/',
    [
        path(
            'sign-up/',
            RegistrationController.as_view(),
            name='sign-up',
        ),
        path(
            'sign-in/',
            SessionController.as_view(serializer=MsgspecSerializer),
            name='sign-in',
        ),
    ],
)
