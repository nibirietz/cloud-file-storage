from capo_s3 import S3Client
from dishka import Provider, Scope, provide

from server.apps.storage.s3_client import BucketName, S3Config, s3_client
from server.apps.storage.services import StorageService


class S3ConfigProvider(Provider):
    @provide(scope=Scope.APP)
    def get_s3_config(self) -> S3Config:
        return S3Config.from_dotenv()


class S3Provider(Provider):
    @provide(scope=Scope.APP)
    def get_s3_client(self, s3_config: S3Config) -> S3Client:
        return s3_client(
            endpoint=s3_config.endpoint,
            credentials=s3_config.credentials,
            force_path_style=True,
        )


class BucketNameProvider(Provider):
    @provide(scope=Scope.APP)
    def get_bucket_name(self) -> BucketName:
        return 'storage'


class StorageServiceProvider(Provider):
    @provide(scope=Scope.APP)
    def get_storage_service(
        self, s3_client: S3Client, bucket_name: BucketName
    ) -> StorageService:
        return StorageService(s3_client, bucket_name)
