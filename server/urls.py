"""
URL configuration for server project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""

from django.contrib import admin
from django.urls import path
from dmr.openapi import OpenAPIConfig, build_schema
from dmr.openapi.views import OpenAPIJsonView, SwaggerView
from dmr.routing import Router

from server.apps.auth.urls import router as auth_router
from server.apps.storage.urls import directory_router, resource_router
from server.apps.users.urls import router as user_router

router = Router(prefix='api/')
router.include(auth_router, namespace='auth')
router.include(user_router, namespace='user')
router.include(resource_router, namespace='resource')
router.include(directory_router, namespace='directory')

config = OpenAPIConfig(
    title='Cloud File Storage',
    version='0.0.1',
)
schema = build_schema(router, config=config)

urlpatterns = [
    router.to_urlpatterns(namespace='api'),
    path('docs/openapi.json/', OpenAPIJsonView.as_view(schema)),
    path('docs/swagger/', SwaggerView.as_view(schema)),
    path('admin/', admin.site.urls),
]
