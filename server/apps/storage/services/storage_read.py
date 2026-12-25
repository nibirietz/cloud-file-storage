from pathlib import PurePosixPath

from capo_s3 import S3Client
from capo_s3.errors import NotFound
from capo_s3.types.head_object_output import HeadObjectOutput
from capo_s3.types.object import Object

from server.apps.storage import path_mapper
from server.apps.storage.exceptions import ResourceNotExists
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
        key = path_mapper.to_key(user_id, file_path)
        head = self.get_resource_head(key)
        if head is None:
            raise ResourceNotExists('Unknown file or dir.')
        if key.endswith('/'):
            return path_mapper.to_directory_data(key)
        return path_mapper.to_file_data(key, head)

    def get_directory_files(
        self, user_id: int, directory_path: str
    ) -> list[ResourceSchema]:
        # TODO: common_prefixes
        key = path_mapper.to_key(user_id, directory_path)
        if self.get_resource_head(key) is None:
            raise ResourceNotExists('Unknown dir.')
        raw_resources = self.s3_client.list_objects_v2(
            bucket=self.bucket_name, prefix=key, delimiter='/'
        )
        resources: list[ResourceSchema] = []
        for raw_resource in raw_resources['contents']:
            if raw_resource['key'] == key:
                continue
            resources.append(self._get_resource(raw_resource['key'], raw_resource))
        return resources

    def _get_resource(self, key: str, resource_info: Object) -> ResourceSchema:
        # TODO
        if key.endswith('/'):
            return path_mapper.to_directory_data(
                key,
            )
        else:
            return path_mapper.to_file_data(
                key=key,
                resource_info=resource_info,
            )
