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
    print(user_id)

    # TODO: убрать хардкод
    s3_client.put_object(
        body=b'bla',
        bucket=bucket_name,
        key=f'user-{user_id}-files/README.md',
    )

    print(bucket_name)
    print(s3_client.list_objects_v2(bucket=bucket_name))

    response = dmr_client.get(
        reverse('api:storage:resource'), query_params={'path': 'README.md'}
    )

    assert response.status_code == HTTPStatus.OK
