import posixpath
from collections.abc import Iterator
from pathlib import PurePosixPath

from capo_s3 import S3Client
from capo_s3.errors import NotFound

from server.apps.storage.exceptions import InvalidPath, ResourceNotExists
from server.apps.storage.schemas import ResourceSchema


class StorageService:
    def __init__(self, s3_client: S3Client, bucket_name: str):
        self.s3_client = s3_client
        self.bucket_name = bucket_name
        self.s3_client.create_bucket(self.bucket_name)

    def is_file_exists(self, file_path: PurePosixPath):
        parsed_file_path = str(file_path)
        try:
            self.s3_client.head_object(bucket=self.bucket_name, key=parsed_file_path)
        except NotFound:
            return False
        return True

    def create_file(self, user_id: int, file_path: str, body: Iterator[bytes]):
        # TODO: add validation
        self.s3_client.put_object(
            bucket=self.bucket_name,
            key=f'user-{user_id}-files/{file_path}',
            body=body,
        )

    def get_file_data(self, file_path: PurePosixPath) -> ResourceSchema:
        user_file = self.s3_client.head_object(self.bucket_name, key=str(file_path))
        folder_path = f'{file_path.parent}/'
        size = user_file['content_length']
        name = str(file_path.name)
        return ResourceSchema(
            path=folder_path,
            name=name,
            type='FILE',
            size=size,
        )

    def get_directory_data(self, directory_path: PurePosixPath) -> ResourceSchema:
        unwrap_folder_path = directory_path.parent.parts[1:]
        folder_path = f'{unwrap_folder_path}/'
        name = str(directory_path.name)
        return ResourceSchema(
            path=folder_path,
            name=name,
            type='DIRECTORY',
        )

    def get_resource_data(self, user_id: int, file_path: str) -> ResourceSchema:
        # TODO: add validation
        start_path = f'user-{user_id}-files'
        if file_path.endswith('\\'):
            raise InvalidPath("Path shouldn't end with \\")
        is_dir = file_path.endswith('/')
        path = start_path / PurePosixPath(file_path)
        path = PurePosixPath(posixpath.normpath(path))
        if not path.is_relative_to(start_path):
            raise InvalidPath('External file!')
        if not self.is_file_exists(path):
            raise ResourceNotExists('Unknown file or dir.')
        if is_dir:
            self.get_directory_data(path)
        return self.get_file_data(path)
