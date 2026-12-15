from typing import Any, ClassVar, TypedDict

from dmr import Controller
from dmr.errors import ErrorType, format_error
from dmr.plugins.msgspec import MsgspecSerializer
from typing_extensions import TypeForm, override


class MessageErrorModel(TypedDict):
    message: str


class BaseController(Controller[MsgspecSerializer]):
    error_model: ClassVar[TypeForm[Any]] = MessageErrorModel

    @override
    def format_error(
        self,
        error: str | Exception,
        *,
        loc: str | list[str | int] | None = None,
        error_type: str | ErrorType | None = None,
    ) -> MessageErrorModel:
        default = format_error(error, loc=loc, error_type=error_type)
        return {'message': '; '.join(detail['msg'] for detail in default['detail'])}
