from collections.abc import Iterator

from capo_s3 import S3Client

from server.apps.storage.s3_client import S3Config


class StorageService:
    def __init__(self, s3_client: S3Client, s3_config: S3Config):
        self.s3_client = s3_client
        self.s3_config = s3_config

    def create_file(self, user_id: int, file_path: str, body: Iterator[bytes]):
        # TODO: add validation
        self.s3_client.put_object(
            bucket=self.s3_config.bucket_name,
            key=f'user-{user_id}-files/{file_path}',
            body=body,
        )

    def get_file_data(self, user_id: int, file_path: str) -> None:
        # TODO: add validation
        path = f'user-{user_id}-files/{file_path}'
        print(self.s3_config)
        print(
            self.s3_client.head_object(
                bucket=self.s3_config.bucket_name,
                key=path,
            )
        )
