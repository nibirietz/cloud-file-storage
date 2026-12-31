from capo_s3 import S3Client
from capo_s3.errors import NotFound
from capo_s3.types.head_object_output import HeadObjectOutput

from server.apps.storage import path_mapper
from server.apps.storage.exceptions import InvalidPath, ResourceNotExists
from server.apps.storage.path_mapper import S3Path
from server.apps.storage.schemas import ResourceSchema


class StorageReadService:
    def __init__(self, s3_client: S3Client, bucket_name: str):
        self.s3_client = s3_client
        self.bucket_name = bucket_name

    def get_resource_head(self, key: str) -> HeadObjectOutput | None:
        try:
            head = self.s3_client.head_object(bucket=self.bucket_name, key=key)
        except NotFound:
            return None
        return head

    def get_user_resource_data(self, user_id: int, file_path: str) -> ResourceSchema:
        path = S3Path.from_user_path(user_id, file_path)
        key = path.key
        if key == f'{path.user_prefix}/':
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
        resources: list[ResourceSchema] = []
        for raw_resource in raw_resources['contents']:
            if raw_resource['key'] == key:
                continue
            resources.append(
                path_mapper.to_file_data(raw_resource['key'], raw_resource)
            )
        for prefix in raw_resources.get('common_prefixes', []):
            resources.append(path_mapper.to_directory_data(prefix['prefix']))
        return resources
