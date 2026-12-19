from __future__ import annotations

from os import getenv

import msgspec
from capo_s3 import Credentials, S3Client
from dishka import Provider, Scope, provide
from dotenv import load_dotenv


class S3MinIoConfig(msgspec.Struct):
    minio_name: str
    minio_password: str
    minio_host: str = 'localhost'
    minio_port: int = 9000
    bucket_name: str = 'storage'

    @property
    def endpoint(self) -> str:
        return f'http://{self.minio_host}:{self.minio_port}'

    @property
    def credentials(self) -> Credentials:
        return Credentials(
            access_key=self.minio_name,
            secret_key=self.minio_password,
        )

    @classmethod
    def from_dotenv(cls) -> S3MinIoConfig:
        load_dotenv()
        return cls(
            minio_name=getenv('MINIO_NAME', 'minio'),
            minio_password=getenv('MINIO_PASSWORD', 'minio'),
            minio_host=getenv('MINIO_HOST', '9000'),
            minio_port=int(getenv('MINIO_PORT', '9000')),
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
