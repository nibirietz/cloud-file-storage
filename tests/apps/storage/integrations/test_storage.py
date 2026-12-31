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


class UserFileCreator:
    def __init__(self, s3_client: S3Client, user_id: int, bucket_name: BucketName):
        self.s3_client = s3_client
        self.user_id = user_id
        self.bucket_name = bucket_name
        self.init_user_directory()

    def init_user_directory(self):
        key = self.prefix
        self.s3_client.put_object(body=b'', bucket=self.bucket_name, key=key)

    @property
    def prefix(self):
        return f'user-{self.user_id}-files/'

    def create(
        self,
        file_path: str,
        body: bytes = b'',
    ) -> None:
        key = f'{self.prefix}{file_path}'
        self.s3_client.put_object(body=body, bucket=self.bucket_name, key=key)


@pytest.mark.django_db
def test_get_unknown_file_returns_404(
    dmr_client: DMRClient, s3_client: S3Client, bucket_name: BucketName
):
    user_id = login_new_user(dmr_client)
    UserFileCreator(s3_client, user_id, bucket_name)

    response = dmr_client.get(
        reverse('api:resource:data'), query_params={'path': 'smoke.png'}
    )

    assert response.status_code == HTTPStatus.NOT_FOUND


@pytest.mark.django_db
def test_get_invalid_path_file_returns_400(
    dmr_client: DMRClient, s3_client: S3Client, bucket_name: BucketName
):
    user_id = login_new_user(dmr_client)
    UserFileCreator(s3_client, user_id, bucket_name)

    response = dmr_client.get(reverse('api:resource:data'), query_params={'path': '\\'})

    assert response.status_code == HTTPStatus.BAD_REQUEST


@pytest.mark.django_db
def test_get_file_returns_200(
    dmr_client: DMRClient, s3_client: S3Client, bucket_name: BucketName
):
    user_id = login_new_user(dmr_client)
    file_creator = UserFileCreator(s3_client, user_id, bucket_name)

    body = b'bla'
    file_creator.create(file_path='README.md', body=body)

    response = dmr_client.get(
        reverse('api:resource:data'), query_params={'path': 'README.md'}
    )

    assert response.status_code == HTTPStatus.OK

    response_data = response.json()
    assert response_data == {
        'path': '/',
        'name': 'README.md',
        'type': 'FILE',
        'size': len(body),
    }


@pytest.mark.django_db
def test_get_external_file_returns_400(
    dmr_client: DMRClient, s3_client: S3Client, bucket_name: BucketName
):
    user1_id = login_new_user(dmr_client)
    file_creator = UserFileCreator(s3_client, user1_id, bucket_name)

    body = b'bla'
    file_path = 'README.md'
    file_creator.create(file_path=file_path, body=body)

    login_new_user(dmr_client)

    response = dmr_client.get(
        reverse('api:resource:data'),
        query_params={'path': f'../user-{user1_id}-files/README.md'},
    )

    assert response.status_code == HTTPStatus.BAD_REQUEST


@pytest.mark.django_db
def test_get_root_data_returns_200(
    dmr_client: DMRClient, s3_client: S3Client, bucket_name: BucketName
):
    user_id = login_new_user(dmr_client)
    UserFileCreator(s3_client, user_id, bucket_name)

    response = dmr_client.get(
        reverse('api:resource:data'),
    )

    assert response.status_code == HTTPStatus.BAD_REQUEST


@pytest.mark.django_db
def test_get_directory_returns_200(
    dmr_client: DMRClient, s3_client: S3Client, bucket_name: BucketName
):
    user_id = login_new_user(dmr_client)
    file_creator = UserFileCreator(s3_client, user_id, bucket_name)

    file_creator.create(file_path='house/')

    response = dmr_client.get(
        reverse('api:resource:data'),
        query_params={'path': 'house/'},
    )

    assert response.status_code == HTTPStatus.OK
    response_data = response.json()
    assert response_data == {
        'path': '/',
        'name': 'house/',
        'type': 'DIRECTORY',
    }


@pytest.mark.django_db
def test_get_root_files_returns_200(
    dmr_client: DMRClient, s3_client: S3Client, bucket_name: BucketName
):
    user_id = login_new_user(dmr_client)
    file_creator = UserFileCreator(s3_client, user_id, bucket_name=bucket_name)

    body = b'bla'
    file_path = 'README.md'

    file_creator.create(file_path='')

    file_creator.create(
        file_path=file_path,
        body=body,
    )
    response = dmr_client.get(reverse('api:directory:data'), query_params={'path': ''})

    assert response.status_code == HTTPStatus.OK

    response_data = response.json()
    assert response_data == [
        {
            'path': '/',
            'name': file_path,
            'type': 'FILE',
            'size': len(body),
        }
    ]


@pytest.mark.django_db
def test_get_directory_files_returns_200(
    dmr_client: DMRClient, s3_client: S3Client, bucket_name: BucketName
):
    user_id = login_new_user(dmr_client)
    file_creator = UserFileCreator(s3_client, user_id, bucket_name)

    file_creator.create(file_path='house/')

    body = b'bla'
    file_name = 'README.md'

    file_creator.create(file_path=f'house/{file_name}', body=body)

    response = dmr_client.get(
        reverse('api:directory:data'),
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


@pytest.mark.django_db
def test_get_invalid_directory_returns_400(
    dmr_client: DMRClient, s3_client: S3Client, bucket_name: BucketName
):
    user_id = login_new_user(dmr_client)
    file_creator = UserFileCreator(s3_client, user_id, bucket_name)

    file_creator.create(file_path='house/')

    body = b'bla'
    file_name = 'README.md'

    file_creator.create(file_path=f'house/{file_name}', body=body)

    response = dmr_client.get(
        reverse('api:directory:data'),
        query_params={'path': 'house\\'},
    )

    assert response.status_code == HTTPStatus.BAD_REQUEST


@pytest.mark.django_db
def test_get_unknown_directory_returns_404(
    dmr_client: DMRClient, s3_client: S3Client, bucket_name: BucketName
):
    user_id = login_new_user(dmr_client)
    file_creator = UserFileCreator(s3_client, user_id, bucket_name)

    file_creator.create(file_path='house/')

    body = b'bla'
    file_name = 'README.md'

    file_creator.create(file_path=f'house/{file_name}', body=body)

    response = dmr_client.get(
        reverse('api:directory:data'),
        query_params={'path': 'rising/'},
    )

    assert response.status_code == HTTPStatus.NOT_FOUND


@pytest.mark.django_db
def test_get_root_file_and_directory_returns_200(
    dmr_client: DMRClient, s3_client: S3Client, bucket_name: BucketName
):
    user_id = login_new_user(dmr_client)
    file_creator = UserFileCreator(s3_client, user_id, bucket_name)

    file_creator.create(file_path='house/')

    body = b'bla'
    file_name = 'README.md'
    file_creator.create(file_path=f'house/{file_name}', body=body)

    body2 = b'musor'
    file2_name = 'musor.md'
    file_creator.create(file_path=file2_name, body=body2)

    response = dmr_client.get(
        reverse('api:directory:data'),
        query_params={'path': '/'},
    )

    assert response.status_code == HTTPStatus.OK
    response_data = response.json()
    assert {
        'path': '/',
        'name': 'house/',
        'type': 'DIRECTORY',
    } in response_data
    assert {
        'path': '/',
        'name': 'musor.md',
        'type': 'FILE',
        'size': len(body2),
    } in response_data


@pytest.mark.django_db
def test_get_directory_with_empty_parameter_returns_200(
    dmr_client: DMRClient, s3_client: S3Client, bucket_name: BucketName
):
    user_id = login_new_user(dmr_client)
    file_creator = UserFileCreator(s3_client, user_id, bucket_name)

    file_creator.create(file_path='house/')

    body = b'bla'
    file_name = 'README.md'
    file_creator.create(file_path=f'house/{file_name}', body=body)

    body2 = b'musor'
    file2_name = 'musor.md'
    file_creator.create(file_path=file2_name, body=body2)

    response = dmr_client.get(
        reverse('api:directory:data'),
    )

    assert response.status_code == HTTPStatus.OK
    response_data = response.json()
    assert {
        'path': '/',
        'name': 'house/',
        'type': 'DIRECTORY',
    } in response_data
    assert {
        'path': '/',
        'name': 'musor.md',
        'type': 'FILE',
        'size': len(body2),
    } in response_data
