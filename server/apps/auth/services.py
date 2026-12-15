from django.contrib.auth.models import User


class AuthError(Exception):
    """Custom exception for authentication problems."""


class RegistrationService:
    def register(self, username: str, password: str) -> User:
        if User.objects.filter(username=username).exists():
            raise AuthError('Пользователь уже существует.')
        return User.objects.create_user(username=username, password=password, email='')
