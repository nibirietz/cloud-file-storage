from http import HTTPStatus

import pytest
from capo_s3 import S3Client
from django.contrib.auth.models import User
from django.urls import reverse
from dmr.test import DMRClient

from server.apps.storage.s3_client import BucketName
from tests.conftest import create_user


@pytest.mark.django_db
def test_get_unknown_file(dmr_client: DMRClient, test_container):
    user = create_user()
    logged = dmr_client.login(username=user.username, password=user.password)
    assert logged

    response = dmr_client.get(
        reverse('api:storage:resource'), query_params={'path': 'smoke.png'}
    )

    assert response.status_code == HTTPStatus.NOT_FOUND


@pytest.mark.django_db
def test_get_file(
    dmr_client: DMRClient,
    test_container,
    s3_client: S3Client,
    bucket_name: BucketName,
):
    user = create_user()
    logged = dmr_client.login(username=user.username, password=user.password)
    assert logged

    user_id = User.objects.get(username=user.username).id

    body = b'bla'
    path = f'user-{user_id}-files/'
    file_name = 'README.md'
    key = f'{path}{file_name}'

    s3_client.create_bucket(bucket=bucket_name)
    s3_client.put_object(
        body=body,
        bucket=bucket_name,
        key=key,
    )

    response = dmr_client.get(
        reverse('api:storage:resource'), query_params={'path': 'README.md'}
    )

    assert response.status_code == HTTPStatus.OK

    response_data = response.json()
    assert response_data == {
        'path': path,
        'name': file_name,
        'type': 'FILE',
        'size': len(body),
    }
