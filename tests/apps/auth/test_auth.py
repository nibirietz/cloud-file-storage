from http import HTTPStatus

import msgspec
import pytest
from django.contrib.auth.models import User
from django.urls import reverse
from dmr.test import DMRClient

from server.apps.auth.constants import MAX_PASSWORD_LENGTH, MIN_PASSWORD_LENGTH
from server.apps.auth.schemas import UserResponse
from tests.conftest import UserRegisterFactory


@pytest.mark.django_db
def test_sign_up_user_with_empty_field_return_400(dmr_client: DMRClient):
    response = dmr_client.post(reverse('api:auth:sign-up'))

    assert response.status_code == HTTPStatus.BAD_REQUEST
    assert 'message' in response.json()


@pytest.mark.django_db
def test_sign_up_user_returns_201(dmr_client: DMRClient):
    data = UserRegisterFactory.build()

    response = dmr_client.post(
        reverse('api:auth:sign-up'),
        data=data,
    )

    assert response.status_code == HTTPStatus.CREATED
    user_response = msgspec.convert(response.json(), type=UserResponse)
    user = User.objects.get(username=user_response.username)
    assert data.username == user_response.username
    assert user.check_password(data.password)


@pytest.mark.django_db
def test_sign_up_user_with_same_username_and_password_returns_400(
    dmr_client: DMRClient,
):
    data = UserRegisterFactory.build()
    data.password = data.username

    response = dmr_client.post(
        reverse('api:auth:sign-up'),
        data=data,
    )

    assert response.status_code == HTTPStatus.BAD_REQUEST
    assert 'message' in response.json()


@pytest.mark.django_db
def test_sign_up_with_short_password_return_400(dmr_client: DMRClient):
    data = UserRegisterFactory.build()
    data.password = data.password[: MIN_PASSWORD_LENGTH - 1]

    response = dmr_client.post(
        reverse('api:auth:sign-up'),
        data=data,
    )

    assert response.status_code == HTTPStatus.BAD_REQUEST
    assert 'message' in response.json()


@pytest.mark.django_db
def test_sign_up_with_long_password_return_400(dmr_client: DMRClient):
    data = UserRegisterFactory.build()
    data.password = data.password + 'A' * MAX_PASSWORD_LENGTH

    response = dmr_client.post(
        reverse('api:auth:sign-up'),
        data=data,
    )

    assert response.status_code == HTTPStatus.BAD_REQUEST
    assert 'message' in response.json()
