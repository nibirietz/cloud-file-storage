from __future__ import annotations

from os import getenv
from typing import Annotated, NewType

import msgspec
from capo_s3 import Credentials, S3Client
from dotenv import load_dotenv


class S3Config(msgspec.Struct):
    username: str
    password: str
    host: str = 'localhost'
    port: int = 9000
    part_size: int = 8 * 1024 * 1024

    @property
    def endpoint(self) -> str:
        return f'http://{self.host}:{self.port}'

    @property
    def credentials(self) -> Credentials:
        return Credentials(
            access_key=self.username,
            secret_key=self.password,
        )

    @classmethod
    def from_dotenv(cls) -> S3Config:
        load_dotenv()
        return cls(
            username=getenv('S3_USER', 'rustfs'),
            password=getenv('S3_PASSWORD', 'rustfs'),
            host=getenv('S3_HOST', 'localhost'),
            port=int(getenv('S3_PORT', '9000')),
        )


BucketName = Annotated[str, 'bucket_name']


def s3_client(
    endpoint: str, credentials: Credentials, force_path_style: bool = True
) -> S3Client:
    return S3Client(
        region='eu-central-1',
        endpoint=endpoint,
        credentials=credentials,
        force_path_style=force_path_style,
    )
