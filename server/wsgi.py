"""
WSGI config for server project.

It exposes the WSGI callable as a module-level variable named ``application``.

For more information on this file, see
https://docs.djangoproject.com/en/6.1/howto/deployment/wsgi/
"""

import os

from dishka import make_container
from django.core.wsgi import get_wsgi_application
from dmr_dishka import setup_dishka

from server.apps.storage.providers import (
    BucketNameProvider,
    S3ConfigProvider,
    S3Provider,
    StorageServiceProvider,
)

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'server.settings')

container = make_container(
    S3ConfigProvider(),
    S3Provider(),
    BucketNameProvider(),
    StorageServiceProvider(),
)
setup_dishka(container)

application = get_wsgi_application()
