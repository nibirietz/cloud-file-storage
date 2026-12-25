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
        is_dir = file_path.endswith('/')
        path = path_mapper.to_path(user_id, file_path)
        parsed_path = str(path)
        if is_dir:
            parsed_path = f'{parsed_path}/'
        head = self.get_resource_head(parsed_path)
        if head is None:
            raise ResourceNotExists('Unknown file or dir.')
        if is_dir:
            return path_mapper.to_directory_data(path)
        return path_mapper.to_file_data(path, head)

    def get_directory_files(
        self, user_id: int, directory_path: str
    ) -> list[ResourceSchema]:
        path = path_mapper.to_path(user_id, directory_path)
        parsed_path = f'{path}/'
        if self.get_resource_head(parsed_path) is None:
            raise ResourceNotExists('Unknown dir.')
        raw_resources = self.s3_client.list_objects_v2(
            bucket=self.bucket_name, prefix=parsed_path, delimiter='/'
        )
        resources: list[ResourceSchema] = []
        for raw_resource in raw_resources['contents']:
            if raw_resource['key'] == parsed_path:
                continue
            resources.append(self._get_resource(raw_resource['key'], raw_resource))
        return resources

    def _get_resource(self, key: str, resource_info: Object) -> ResourceSchema:
        if key.endswith('/'):
            return path_mapper.to_directory_data(
                PurePosixPath(key),
            )
        else:
            return path_mapper.to_file_data(
                file_path=PurePosixPath(key),
                resource_info=resource_info,
            )
