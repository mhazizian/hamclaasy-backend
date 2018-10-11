from django.conf.urls import url
from . import views

app_name = 'app.notification'

urlpatterns = [
    url(r'^unregister-device/$', views.UnregisterDeviceView.as_view()),
    url(r'^devices/$', views.FCMDeviceAuthorizedViewSet.as_view(
        {
            'get': 'list',
            'post': 'create',
        }
    )),
    url(r'^class-view/notification-data/$', views.SendNotificationDataView.as_view())
]
