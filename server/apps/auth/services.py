from django.contrib.auth.models import User


class AuthError(Exception):
    pass


class RegistrationService:
    def register(self, username: str, password: str) -> User:
        if User.objects.filter(username=username):
            raise AuthError('Пользователь уже существует.')
        return User.objects.create_user(username, password)
