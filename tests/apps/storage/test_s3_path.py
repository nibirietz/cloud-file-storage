import pytest

from server.apps.storage.exceptions import InvalidPath
from server.apps.storage.path_mapper import S3Path


def test_prefix():
    s3_path = S3Path.from_user_path(1, 'README.md')
    assert s3_path.user_prefix == 'user-1-files'


def test_simple_user_file():
    s3_path = S3Path.from_user_path(1, 'README.md')
    assert s3_path.user_view == 'README.md'
    assert s3_path.key == 'user-1-files/README.md'


def test_root():
    s3_path = S3Path.from_user_path(1, '')
    assert s3_path.user_view == '/'
    assert s3_path.key == 'user-1-files/'


def test_external_directory():
    with pytest.raises(InvalidPath):
        S3Path.from_user_path(1, '../user-2-files/README.md')


def test_parent_file():
    s3_path = S3Path.from_user_path(1, 'files/../README.md')
    assert s3_path.user_view == 'README.md'
    assert s3_path.key == 'user-1-files/README.md'
