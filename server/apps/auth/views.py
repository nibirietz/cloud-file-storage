from dmr import Controller
from dmr.plugins.msgspec import BodyMsgspec, MsgspecSerializer

from server.apps.auth.dtos import UserInput, UserOutput
from server.apps.auth.services import RegistrationService


class RegistrationController(Controller[MsgspecSerializer]):
    auth = None
    service: RegistrationService = RegistrationService()

    def post(self, parsed_body: BodyMsgspec[UserInput]) -> UserOutput:
        user = self.service.register(
            username=parsed_body.username,
            password=parsed_body.password,
        )
        return UserOutput(user.username)
