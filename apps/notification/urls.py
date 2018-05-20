from django.conf.urls import url
from . import views

urlpatterns = [
        url(r'^$', views.FCMDeviceAuthorizedViewSet.as_view(
        {
            'get': 'list',
            'post': 'create',
        }
    )),
]
