import posixpath
from pathlib import PurePosixPath

from capo_s3.types.head_object_output import HeadObjectOutput
from capo_s3.types.object import Object

from server.apps.storage.exceptions import InvalidPath
from server.apps.storage.schemas import ResourceSchema


def to_key(user_id: int, file_path: str) -> str:
    file_path = file_path.strip()
    if file_path == '/':
        file_path = ''
    is_dir = file_path.endswith('/') or file_path == ''
    start_path = f'user-{user_id}-files'
    if '\\' in file_path:
        raise InvalidPath("Path shouldn't contain \\")
    path = start_path / PurePosixPath(file_path)
    path = PurePosixPath(posixpath.normpath(path))
    if not path.is_relative_to(start_path):
        raise InvalidPath('External file!')
    if is_dir:
        return f'{path}/'
    return str(path)


def to_user_path(key: str) -> str:
    path = PurePosixPath(key)
    return str(PurePosixPath(*path.parts[1:]))


def to_user_folder_view(path: str) -> str:
    if path == '.':
        return '/'
    else:
        return f'{path}/'


def to_file_data(
    key: str,
    resource_info: HeadObjectOutput | Object,
) -> ResourceSchema:
    file_path = PurePosixPath(to_user_path(key))
    unwrap_folder_path = file_path.parent
    folder_path = to_user_folder_view(str(unwrap_folder_path))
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


def to_directory_data(key: str) -> ResourceSchema:
    key_path = PurePosixPath(to_user_path(key))
    unwrap_folder_path = key_path.parent
    folder_path = to_user_folder_view(str(unwrap_folder_path))
    name = f'{key_path.name}/'
    return ResourceSchema(
        path=folder_path,
        name=name,
        type='DIRECTORY',
    )
