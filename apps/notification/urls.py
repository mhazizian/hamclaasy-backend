from django.conf.urls import url
from . import views

urlpatterns = [
        url(r'^api/devices/', views.FCMDeviceAuthorizedViewSet.as_view(
        {
            'get': 'list',
            'post': 'create',
            'put': 'update'
        }
    )),
]
