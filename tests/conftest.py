import random
from typing import final
from uuid import uuid4

import pytest
from capo_s3 import S3Client
from dishka import Provider, Scope, from_context, make_container, provide
from django.contrib.auth.models import User
from dmr_dishka import setup_dishka
from faker import Faker
from polyfactory import Use
from polyfactory.factories.msgspec_factory import MsgspecFactory
from testcontainers.core.container import DockerContainer
from testcontainers.core.wait_strategies import HttpWaitStrategy

from server.apps.auth.constants import MAX_PASSWORD_LENGTH, MIN_PASSWORD_LENGTH
from server.apps.auth.schemas import UserRegister
from server.apps.storage.providers import S3Provider, StorageServiceProvider
from server.apps.storage.s3_client import S3Config

fake = Faker()


def valid_password() -> str:
    length = random.randint(MIN_PASSWORD_LENGTH, MAX_PASSWORD_LENGTH)  # noqa: S311
    base = fake.password(length=length, special_chars=False)
    chars = list(base + random.choice('@$!%*?&'))  # noqa: S311
    random.shuffle(chars)
    return ''.join(chars)


@final
class UserRegisterFactory(MsgspecFactory[UserRegister]):
    __check_model__ = True
    password = Use(valid_password)


def create_user() -> UserRegister:
    user = UserRegisterFactory.build()
    User.objects.create_user(username=user.username, password=user.password)
    return user


class RustFSContainer(DockerContainer):
    def __init__(
        self,
        name: str = 'rustfsadmin',
        password: str = 'rustfsadmin',  # noqa: S107
        image: str = 'rustfs/rustfs:latest',
    ):
        super().__init__(image)
        self.access_key = name
        self.secret_key = password

        self.with_exposed_ports(10000)
        self.with_env('RUSTFS_ACCESS_KEY', self.access_key)
        self.with_env('RUSTFS_SECRET_KEY', self.secret_key)
        self.with_env('RUSTFS_VOLUMES', '/data')
        self.with_env('RUSTFS_ADDRESS', ':10000')
        self.with_env('RUSTFS_CONSOLE_ADDRESS', ':10001')
        self.waiting_for(HttpWaitStrategy(10000, '/health').for_status_code(200))


class TestS3ConfigProvider(Provider):
    rustfs = from_context(provides=RustFSContainer, scope=Scope.APP)

    @provide(scope=Scope.APP, override=True)
    def get_s3_config(self, rustfs: RustFSContainer) -> S3Config:
        return S3Config(
            username=rustfs.access_key,
            password=rustfs.secret_key,
            host=rustfs.get_container_host_ip(),
            port=int(rustfs.get_exposed_port(10000)),
        )


class TestBucketNameProvider(Provider):
    @provide(scope=Scope.REQUEST)
    def get_bucket_name(self, s3_client: S3Client) -> str:
        bucket_name = f'test-{uuid4()}'
        s3_client.create_bucket(bucket_name)
        return bucket_name


@pytest.fixture(scope='session')
def rustfs_container() -> Iterable[RustFSContainer]:
    with RustFSContainer() as rustfs:
        yield rustfs


@pytest.fixture(autouse=True, scope='session')
def test_container(rustfs_container):
    container = make_container(
        TestS3ConfigProvider(),
        TestBucketNameProvider(),
        S3Provider(),
        StorageServiceProvider(),
        context={RustFSContainer: rustfs_container},
    )
    setup_dishka(container)
    yield container
    container.close()
