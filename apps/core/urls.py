from django.conf.urls import url, include
from django.contrib.auth import views as auth_views
from django.urls import reverse_lazy
from fcm_django.api.rest_framework import FCMDeviceViewSet, \
    FCMDeviceAuthorizedViewSet
from rest_framework import routers

from . import views


router = routers.DefaultRouter()
router.register(r'', FCMDeviceAuthorizedViewSet)

urlpatterns = [
    url(r'^$', views.LoginView.as_view(), name="login"),
    url(r'^logout/$', auth_views.logout, {'next_page': reverse_lazy('core:login')},
        name='logout'),
    url(r'^profile/$', views.ProfileView.as_view(), name="profile"),

    url(r'^api/init/$', views.InitialView.as_view()),
    url(r'^api/oauth/token/$', views.TokenView.as_view()),
    url(r'^api/devices/', include(router.urls)),

    url(r'^backtory/download/$', views.backtory_download_webhook),
]
