import posixpath
from pathlib import PurePosixPath

from server.apps.storage.exceptions import InvalidPath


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
