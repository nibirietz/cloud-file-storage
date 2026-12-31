from capo_s3 import S3Client
from capo_s3.errors import NotFound
from capo_s3.types.head_object_output import HeadObjectOutput

from server.apps.storage import path_mapper
from server.apps.storage.exceptions import InvalidPath, ResourceNotExists
from server.apps.storage.schemas import ResourceSchema
from server.apps.storage.services.s3_path import S3Path


class StorageReadService:
    def __init__(self, s3_client: S3Client, bucket_name: str):
        self.s3_client = s3_client
        self.bucket_name = bucket_name

    def get_resource_head(self, key: str) -> HeadObjectOutput | None:
        try:
            return self.s3_client.head_object(bucket=self.bucket_name, key=key)
        except NotFound:
            return None

    def get_user_resource_data(
        self, user_id: int, resource_path: str
    ) -> ResourceSchema:
        path = S3Path.from_user_path(user_id, resource_path)
        key = path.key
        if path.is_root:
            raise InvalidPath('Get resource root is invalid')
        head = self.get_resource_head(key)
        if head is None:
            raise ResourceNotExists('Unknown file or dir.')
        if key.endswith('/'):
            return path_mapper.to_directory_data(key)
        return path_mapper.to_file_data(key, head)

    def get_directory_files(
        self, user_id: int, directory_path: str
    ) -> list[ResourceSchema]:
        key = S3Path.from_user_path(user_id, directory_path).key
        if self.get_resource_head(key) is None:
            raise ResourceNotExists('Unknown dir.')
        raw_resources = self.s3_client.list_objects_v2(
            bucket=self.bucket_name, prefix=key, delimiter='/'
        )
        files = [
            path_mapper.to_file_data(raw_resource['key'], raw_resource)
            for raw_resource in raw_resources['contents']
            if raw_resource['key'] != key
        ]
        directories = [
            path_mapper.to_directory_data(prefix['prefix'])
            for prefix in raw_resources.get('common_prefixes', [])
        ]
        return files + directories
