from pathlib import PurePosixPath


def to_user_path(path: PurePosixPath) -> PurePosixPath:
    return PurePosixPath(*path.parts[1:])


def to_user_folder_view(path: PurePosixPath) -> str:
    if path == PurePosixPath('.'):
        return '/'
    else:
        return f'{path}/'
