import posixpath
from pathlib import PurePosixPath

from capo_s3.types.head_object_output import HeadObjectOutput
from capo_s3.types.object import Object

from server.apps.storage.exceptions import InvalidPath
from server.apps.storage.schemas import ResourceSchema


def to_path(user_id: int, file_path: str) -> PurePosixPath:
    start_path = f'user-{user_id}-files'
    if '\\' in file_path:
        raise InvalidPath("Path shouldn't contain \\")
    path = start_path / PurePosixPath(file_path)
    path = PurePosixPath(posixpath.normpath(path))
    if not path.is_relative_to(start_path):
        raise InvalidPath('External file!')
    return path


def to_user_path(path: PurePosixPath) -> PurePosixPath:
    return PurePosixPath(*path.parts[1:])


def to_user_folder_view(path: PurePosixPath) -> str:
    if path == PurePosixPath('.'):
        return '/'
    else:
        return f'{path}/'


def to_file_data(
    file_path: PurePosixPath,
    resource_info: HeadObjectOutput | Object,
) -> ResourceSchema:
    unwrap_folder_path = to_user_path(file_path).parent
    folder_path = to_user_folder_view(unwrap_folder_path)
    if 'content_length' in resource_info:
        size = resource_info.get('content_length')
    elif 'size' in resource_info:
        size = resource_info.get('size')
    name = str(file_path.name)
    return ResourceSchema(
        path=folder_path,
        name=name,
        type='FILE',
        size=size,
    )


def to_directory_data(directory_path: PurePosixPath) -> ResourceSchema:
    unwrap_folder_path = to_user_path(directory_path).parent
    folder_path = to_user_folder_view(unwrap_folder_path)
    name = f'{directory_path.name}/'
    return ResourceSchema(
        path=folder_path,
        name=name,
        type='DIRECTORY',
    )
