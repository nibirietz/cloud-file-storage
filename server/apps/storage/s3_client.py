from __future__ import annotations

from os import getenv

import msgspec
from capo_s3 import Credentials, S3Client
from dishka import Provider, Scope, provide
from dotenv import load_dotenv


class S3MinIoConfig(msgspec.Struct):
    name: str
    password: str
    host: str = 'localhost'
    port: int = 9000
    bucket_name: str = 'storage'

    @property
    def endpoint(self) -> str:
        return f'http://{self.host}:{self.port}'

    @property
    def credentials(self) -> Credentials:
        return Credentials(
            access_key=self.name,
            secret_key=self.password,
        )

    @classmethod
    def from_dotenv(cls) -> S3MinIoConfig:
        load_dotenv()
        return cls(
            name=getenv('MINIO_NAME', 'minio'),
            password=getenv('MINIO_PASSWORD', 'minio'),
            host=getenv('MINIO_HOST', '9000'),
            port=int(getenv('MINIO_PORT', '9000')),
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
    def get_s3_config(self) -> S3MinIoConfig:
        return S3MinIoConfig.from_dotenv()


class S3Provider(Provider):
    @provide(scope=Scope.APP)
    def get_s3_client(self, s3_config: S3MinIoConfig) -> S3Client:
        return s3_client(
            endpoint=s3_config.endpoint,
            credentials=s3_config.credentials,
            force_path_style=True,
        )
