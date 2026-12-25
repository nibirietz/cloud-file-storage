import pytest
from capo_s3 import S3Client
from dishka import make_container
from dmr_dishka import setup_dishka

from server.apps.storage.providers import (
    S3Provider,
    StorageServiceProvider,
)
from server.apps.storage.s3_client import BucketName
from server.apps.storage.services.storage_read import StorageReadService
from tests.conftest import (
    RustFSContainer,
    TestBucketNameProvider,
    TestS3ConfigProvider,
)


@pytest.fixture(scope='function', autouse=True)
def test_container(rustfs_container):
    container = make_container(
        TestS3ConfigProvider(),
        S3Provider(),
        TestBucketNameProvider(),
        StorageServiceProvider(),
        context={
            RustFSContainer: rustfs_container,
        },
    )
    setup_dishka(container)

    yield container
    container.close()


@pytest.fixture(scope='function')
def service(test_container) -> StorageReadService:
    return test_container.get(StorageReadService)


@pytest.fixture(scope='function')
def s3_client(test_container) -> S3Client:
    return test_container.get(S3Client)


@pytest.fixture(scope='function')
def bucket_name(test_container) -> BucketName:
    return test_container.get(BucketName)


@pytest.fixture(scope='function', autouse=True)
def create_bucket(s3_client: S3Client, bucket_name: BucketName):
    s3_client.create_bucket(bucket=bucket_name)
