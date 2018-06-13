from django.conf.urls import url
from django.contrib.auth import views as auth_views

from . import views
from apps.notification.views import FCMDeviceAuthorizedViewSet

urlpatterns = [
    url(r'^$', views.LoginView.as_view(), name="login"),

    url(r'^api/logout/$', views.LogoutView.as_view(), name='logout-android'),
    url(r'^api/logout/web/$', views.web_logout, name='logout-web'),


    url(r'^api/devices/$', FCMDeviceAuthorizedViewSet.as_view(
        {
            'get': 'list',
            'post': 'create',
        }
    )),

    url(r'^profile/$', views.ProfileView.as_view(), name="profile"),
    url(r'^api/init/$', views.InitialView.as_view()),
    url(r'^api/oauth/token/$', views.TokenView.as_view()),
    url(r'^api/faq/$', views.FAQList.as_view()),
    url(r'^faq/$', views.faq_view),

    url(r'^backtory/download/$', views.backtory_download_webhook),
]
