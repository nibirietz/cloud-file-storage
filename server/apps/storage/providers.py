from collections.abc import Generator

from capo_s3 import S3Client
from dishka import Provider, Scope, provide

from server.apps.storage.s3_client import BucketName, S3Config, s3_client
from server.apps.storage.services.storage_read import StorageReadService


class S3ConfigProvider(Provider):
    @provide(scope=Scope.APP)
    def get_s3_config(self) -> S3Config:
        return S3Config.from_dotenv()


class S3Provider(Provider):
    @provide(scope=Scope.APP)
    def get_s3_client(self, s3_config: S3Config) -> Generator[S3Client]:
        with s3_client(
            endpoint=s3_config.endpoint,
            credentials=s3_config.credentials,
            force_path_style=True,
        ) as client:
            yield client


class BucketNameProvider(Provider):
    @provide(scope=Scope.APP)
    def get_bucket_name(self) -> BucketName:
        return 'storage'


class StorageServiceProvider(Provider):
    @provide(scope=Scope.APP)
    def get_storage_service(
        self, s3_client: S3Client, bucket_name: BucketName
    ) -> StorageReadService:
        s3_client.create_bucket(bucket=bucket_name)
        return StorageReadService(s3_client, bucket_name)
