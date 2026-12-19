from collections.abc import Iterator

from capo_s3 import S3Client

from server.apps.storage.s3_client import S3MinIoConfig


class StorageService:
    def __init__(self, s3_client: S3Client, s3_config: S3MinIoConfig):
        self.s3_client = s3_client
        self.s3_config = s3_config

    def create_file(self, user_id: int, file_path: str, body: Iterator[bytes]):
        # TODO: add validation
        with self.s3_client as s3:
            s3.put_object(
                bucket=self.s3_config.bucket_name,
                key=f'user-{user_id}-files/{file_path}',
                body=body,
            )

    def get_file(self, user_id: int, file_path: str) -> Iterator[bytes]:
        # TODO: add validation
        with self.s3_client as s3:
            with s3.get_object(
                bucket=self.s3_config.bucket_name,
                key=f'user-{user_id}-files/{file_path}',
            ) as response:
                yield from response['body']
