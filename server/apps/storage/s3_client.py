from __future__ import annotations

from os import getenv

import msgspec
from capo_s3 import Credentials, S3Client
from dishka import Provider, Scope, provide
from dotenv import load_dotenv


class S3Config(msgspec.Struct):
    usernname: str
    password: str
    host: str = 'localhost'
    port: int = 9000
    bucket_name: str = 'storage'
    part_size: int = 8 * 1024 * 1024

    @property
    def endpoint(self) -> str:
        return f'http://{self.host}:{self.port}'

    @property
    def credentials(self) -> Credentials:
        return Credentials(
            access_key=self.usernname,
            secret_key=self.password,
        )

    @classmethod
    def from_dotenv(cls) -> S3Config:
        load_dotenv()
        return cls(
            usernname=getenv('S3_USER', 'rustfs'),
            password=getenv('S3_PASSWORD', 'rustfs'),
            host=getenv('S3_HOST', '9000'),
            port=int(getenv('S3_PORT', '9000')),
            bucket_name=getenv('BUCKET_NAME', 'storage'),
        )


def s3_client(
    endpoint: str, credentials: Credentials, force_path_style: bool = True
) -> S3Client:
    return S3Client(
        endpoint=endpoint,
        credentials=credentials,
        force_path_style=force_path_style,
    )


class S3ConfigProvider(Provider):
    @provide(scope=Scope.APP)
    def get_s3_config(self) -> S3Config:
        return S3Config.from_dotenv()


class S3Provider(Provider):
    @provide(scope=Scope.APP)
    def get_s3_client(self, s3_config: S3Config) -> S3Client:
        return s3_client(
            endpoint=s3_config.endpoint,
            credentials=s3_config.credentials,
            force_path_style=True,
        )
