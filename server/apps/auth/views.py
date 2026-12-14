from django.shortcuts import render
from dmr import Controller
from dmr.plugins.msgspec import MsgspecSerializer


class AuthController(Controller[MsgspecSerializer]):
    def get(self) -> dict[str, str]:
        return {'message': 'test'}
