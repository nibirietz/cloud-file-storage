from http import HTTPStatus

import pytest
from capo_s3 import S3Client
from django.contrib.auth.models import User
from django.urls import reverse
from dmr.test import DMRClient

from server.apps.storage.s3_client import BucketName
from tests.conftest import create_user


def login_new_user(dmr_client: DMRClient) -> int:
    user = create_user()
    logged = dmr_client.login(username=user.username, password=user.password)
    assert logged

    user_id = User.objects.get(username=user.username).id
    return user_id


@pytest.mark.django_db
def test_get_unknown_file_returns_404(dmr_client: DMRClient):
    user = create_user()
    logged = dmr_client.login(username=user.username, password=user.password)
    assert logged

    response = dmr_client.get(
        reverse('api:storage:resource'), query_params={'path': 'smoke.png'}
    )

    assert response.status_code == HTTPStatus.NOT_FOUND


@pytest.mark.django_db
def test_get_file_returns_200(
    dmr_client: DMRClient, s3_client: S3Client, bucket_name: BucketName
):
    user_id = login_new_user(dmr_client)

    body = b'bla'
    path = f'user-{user_id}-files/'
    file_name = 'README.md'
    key = f'{path}{file_name}'

    s3_client.put_object(body=body, bucket=bucket_name, key=key)

    response = dmr_client.get(
        reverse('api:storage:resource'), query_params={'path': 'README.md'}
    )

    assert response.status_code == HTTPStatus.OK

    response_data = response.json()
    assert response_data == {
        'path': '/',
        'name': file_name,
        'type': 'FILE',
        'size': len(body),
    }


@pytest.mark.django_db
def test_get_external_file_returns_400(
    dmr_client: DMRClient, s3_client: S3Client, bucket_name: BucketName
):
    user1_id = login_new_user(dmr_client)

    body = b'bla'
    path = f'user-{user1_id}-files/'
    file_name = 'README.md'
    key = f'{path}{file_name}'

    s3_client.put_object(body=body, bucket=bucket_name, key=key)

    login_new_user(dmr_client)

    response = dmr_client.get(
        reverse('api:storage:resource'),
        query_params={'path': f'../user-{user1_id}-files/README.md'},
    )

    assert response.status_code == HTTPStatus.BAD_REQUEST


@pytest.mark.django_db
def test_get_directory_returns_400(
    dmr_client: DMRClient, s3_client: S3Client, bucket_name: BucketName
):
    user_id = login_new_user(dmr_client)

    path = f'user-{user_id}-files/'
    dir_name = 'house/'
    key = f'{path}{dir_name}'

    s3_client.put_object(body=b'', bucket=bucket_name, key=key)

    response = dmr_client.get(
        reverse('api:storage:resource'),
        query_params={'path': 'house/'},
    )

    assert response.status_code == HTTPStatus.OK
    response_data = response.json()
    assert response_data == {
        'path': '/',
        'name': dir_name,
        'type': 'DIRECTORY',
    }


@pytest.mark.django_db
def test_get_root_files_returns_400(
    dmr_client: DMRClient, s3_client: S3Client, bucket_name: BucketName
):
    user_id = login_new_user(dmr_client)

    body = b'bla'
    path = f'user-{user_id}-files/'
    file_name = 'README.md'
    key = f'{path}{file_name}'

    s3_client.put_object(body=b'', bucket=bucket_name, key=path)
    s3_client.put_object(body=body, bucket=bucket_name, key=key)

    response = dmr_client.get(
        reverse('api:storage:directory'), query_params={'path': ''}
    )

    assert response.status_code == HTTPStatus.OK

    response_data = response.json()
    assert response_data == [
        {
            'path': '/',
            'name': file_name,
            'type': 'FILE',
            'size': len(body),
        }
    ]


@pytest.mark.django_db
def test_get_directory_files_returns_400(
    dmr_client: DMRClient, s3_client: S3Client, bucket_name: BucketName
):
    user_id = login_new_user(dmr_client)

    path = f'user-{user_id}-files/'
    dir_name = 'house/'
    key = f'{path}{dir_name}'

    s3_client.put_object(body=b'', bucket=bucket_name, key=key)

    body = b'bla'
    path = f'user-{user_id}-files/house/'
    file_name = 'README.md'
    key = f'{path}{file_name}'

    s3_client.put_object(body=body, bucket=bucket_name, key=key)

    response = dmr_client.get(
        reverse('api:storage:directory'),
        query_params={'path': 'house/'},
    )

    assert response.status_code == HTTPStatus.OK
    response_data = response.json()
    assert response_data == [
        {
            'path': 'house/',
            'name': file_name,
            'type': 'FILE',
            'size': len(body),
        }
    ]
