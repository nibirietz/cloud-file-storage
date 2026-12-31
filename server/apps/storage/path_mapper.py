from capo_s3.types.head_object_output import HeadObjectOutput
from capo_s3.types.object import Object

from server.apps.storage.schemas import ResourceSchema
from server.apps.storage.services.s3_path import S3Path


def to_file_data(
    key: str,
    resource_info: HeadObjectOutput | Object,
) -> ResourceSchema:
    s3_path = S3Path.from_key(key)
    folder_path = s3_path.parent_folder.user_view
    if 'content_length' in resource_info:
        size = resource_info.get('content_length')
    elif 'size' in resource_info:
        size = resource_info.get('size')
    name = str(s3_path.full_path.name)
    return ResourceSchema(
        path=folder_path,
        name=name,
        type='FILE',
        size=size,
    )


def to_directory_data(key: str) -> ResourceSchema:
    s3_path = S3Path.from_key(key)
    folder_path = s3_path.parent_folder.user_view
    directory_name = s3_path.full_path.name
    name = f'{directory_name}/'
    return ResourceSchema(
        path=folder_path,
        name=name,
        type='DIRECTORY',
    )
