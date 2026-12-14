from dmr.routing import Router, path

from server.apps.auth.services import RegistrationService
from server.apps.auth.views import RegistrationController

router = Router(
    'auth/',
    [
        path(
            'sign-up/',
            RegistrationController.as_view(service=RegistrationService()),
            name='sign-up',
        ),
    ],
)
