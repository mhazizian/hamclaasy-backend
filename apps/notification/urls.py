from django.conf.urls import url
from . import views

urlpatterns = [
    url(r'^unregister-device/$', views.UnregisterDeviceView.as_view()),
    url(r'^devices/$', views.FCMDeviceAuthorizedViewSet.as_view(
        {
            'get': 'list',
            'post': 'create',
        }
    )),
    url(r'^send-data-to-other-my-devices/$', views.SendDataToOtherMyDevicesView.as_view())
]
