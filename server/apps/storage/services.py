import posixpath
from collections.abc import Iterator
from pathlib import PurePosixPath

from capo_s3 import S3Client
from capo_s3.errors import NotFound

from server.apps.storage import path_mapper
from server.apps.storage.exceptions import InvalidPath, ResourceNotExists
from server.apps.storage.schemas import ResourceSchema


class StorageService:
    def __init__(self, s3_client: S3Client, bucket_name: str):
        self.s3_client = s3_client
        self.bucket_name = bucket_name
        self.s3_client.create_bucket(self.bucket_name)

    def is_resource_exists(self, file_path: str):
        try:
            self.s3_client.head_object(bucket=self.bucket_name, key=file_path)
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
        unwrap_folder_path = path_mapper.to_user_path(file_path).parent
        folder_path = path_mapper.to_user_folder_view(unwrap_folder_path)
        size = user_file['content_length']
        name = str(file_path.name)
        return ResourceSchema(
            path=folder_path,
            name=name,
            type='FILE',
            size=size,
        )

    def get_directory_data(self, directory_path: PurePosixPath) -> ResourceSchema:
        unwrap_folder_path = path_mapper.to_user_path(directory_path).parent
        folder_path = path_mapper.to_user_folder_view(unwrap_folder_path)
        name = f'{directory_path.name}/'
        return ResourceSchema(
            path=folder_path,
            name=name,
            type='DIRECTORY',
        )

    def get_resource_data(self, user_id: int, file_path: str) -> ResourceSchema:
        # TODO: add validation
        start_path = f'user-{user_id}-files'
        if '\\' in file_path:
            raise InvalidPath("Path shouldn't contain \\")
        is_dir = file_path.endswith('/')
        path = start_path / PurePosixPath(file_path)
        path = PurePosixPath(posixpath.normpath(path))
        if not path.is_relative_to(start_path):
            raise InvalidPath('External file!')
        parsed_path = str(path)
        if is_dir:
            parsed_path = f'{parsed_path}/'
        if not self.is_resource_exists(parsed_path):
            raise ResourceNotExists('Unknown file or dir.')
        if is_dir:
            return self.get_directory_data(path)
        return self.get_file_data(path)
