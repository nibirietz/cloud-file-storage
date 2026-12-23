from typing import Iterator

import pytest
from capo_s3 import S3Client
from dishka import make_container
from dmr_dishka import setup_dishka

from server.apps.storage.providers import (
    BucketNameProvider,
    S3Provider,
    StorageServiceProvider,
)
from server.apps.storage.s3_client import BucketName
from server.apps.storage.services import StorageService
from tests.conftest import RustFSContainer, S3ConfigProvider


@pytest.fixture(scope='function')
def test_container(rustfs_container):
    container = make_container(
        S3ConfigProvider(),
        BucketNameProvider(),
        S3Provider(),
        StorageServiceProvider(),
        context={
            RustFSContainer: rustfs_container,
        },
    )
    setup_dishka(container)

    yield container
    container.close()


@pytest.fixture(scope='function')
def service(test_container) -> StorageService:
    return test_container.get(StorageService)


@pytest.fixture(scope='function')
def s3_client(test_container) -> S3Client:
    return test_container.get(S3Client)


@pytest.fixture(scope='function')
def bucket_name(test_container) -> BucketName:
    return test_container.get(BucketName)
