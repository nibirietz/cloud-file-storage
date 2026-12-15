from http import HTTPStatus

import pytest
from django.urls import reverse
from dmr.test import DMRClient


@pytest.mark.django_db
def test_sign_up_with_empty_field_return_400(dmr_client: DMRClient):
    response = dmr_client.post(reverse('api:auth:sign-up'))

    assert response.status_code == HTTPStatus.BAD_REQUEST
