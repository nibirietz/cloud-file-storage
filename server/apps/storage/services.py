from collections.abc import Iterator
from pathlib import PurePosixPath

from capo_s3 import S3Client
from capo_s3.errors import NotFound

from server.apps.storage.exceptions import InvalidPath
from server.apps.storage.s3_client import S3Config
from server.apps.storage.schemas import ResourceSchema


class StorageService:
    def __init__(self, s3_client: S3Client, s3_config: S3Config):
        self.s3_client = s3_client
        self.s3_config = s3_config

    def is_file_exists(self, file_path: str):
        try:
            self.s3_client.head_object(bucket=self.s3_config.bucket_name, key=file_path)
        except NotFound:
            return False
        return True

    def create_file(self, user_id: int, file_path: str, body: Iterator[bytes]):
        # TODO: add validation
        self.s3_client.put_object(
            bucket=self.s3_config.bucket_name,
            key=f'user-{user_id}-files/{file_path}',
            body=body,
        )

    def get_resource_data(self, user_id: int, file_path: str) -> ResourceSchema:
        # TODO: add validation
        start_path = f'user-{user_id}-files'
        if file_path.endswith('\\'):
            raise InvalidPath("Path shouldn't end with \\")
        is_dir = file_path.endswith('/')
        path = start_path / PurePosixPath(file_path)

        return ResourceSchema('', '', 'FILE')
