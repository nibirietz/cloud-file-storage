from __future__ import annotations

import posixpath
from dataclasses import dataclass
from pathlib import PurePosixPath

from server.apps.storage.exceptions import InvalidPath


@dataclass
class S3Path:
    user_prefix: str
    full_path: PurePosixPath
    is_dir: bool

    @classmethod
    def from_key(cls, key: str) -> S3Path:
        is_dir = key.endswith('/')
        full_path = PurePosixPath(key)
        parts = full_path.parts
        prefix = parts[0]
        return cls(
            user_prefix=prefix,
            full_path=full_path,
            is_dir=is_dir,
        )

    @classmethod
    def from_user_path(cls, user_id: int, user_path: str) -> S3Path:
        user_path = user_path.strip()
        if user_path == '/':
            user_path = ''
        is_dir = user_path.endswith('/') or user_path == ''
        start_path = f'user-{user_id}-files'
        if '\\' in user_path:
            raise InvalidPath("Path shouldn't contain \\")
        full_path = PurePosixPath(posixpath.normpath(f'{start_path}/{user_path}'))
        if not full_path.is_relative_to(start_path):
            raise InvalidPath('External file!')
        return cls(
            user_prefix=start_path,
            full_path=full_path,
            is_dir=is_dir,
        )

    @property
    def key(self) -> str:
        if self.is_dir:
            return f'{self.full_path}/'
        return str(self.full_path)

    @property
    def user_view(self) -> str:
        parts = self.full_path.parts
        file_path = PurePosixPath(*parts[1:])
        if self.is_dir:
            if file_path == PurePosixPath('.'):
                return '/'
            return f'{file_path}/'
        else:
            return str(file_path)

    @property
    def parent_folder(self) -> S3Path:
        return S3Path(
            user_prefix=self.user_prefix,
            full_path=self.full_path.parent,
            is_dir=True,
        )

    @property
    def is_root(self) -> bool:
        return self.key == f'{self.user_prefix}/'
