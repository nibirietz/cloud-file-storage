from http import HTTPStatus

import pytest
from django.urls import reverse
from dmr.test import DMRClient

from tests.conftest import create_user


@pytest.mark.django_db
def test_get_unknown_file(dmr_client: DMRClient, rustfs_container):
    user = create_user()
    logged = dmr_client.login(username=user.username, password=user.password)
    assert logged

    response = dmr_client.get(
        reverse('api:storage:resource'), query_params={'path': 'smoke.png'}
    )

    assert response.status_code == HTTPStatus.NOT_FOUND
