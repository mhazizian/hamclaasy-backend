from django.conf.urls import url
from django.contrib.auth import views as auth_views

from . import views

urlpatterns = [
    url(r'^$', views.LoginView.as_view(), name="login"),
    url(r'^logout/$', auth_views.logout, name='logout'),
    url(r'^profile/$', views.ProfileView.as_view(), name="profile"),

    url(r'^api/init/$', views.InitialView.as_view()),
    url(r'^api/oauth/token/$', views.TokenView.as_view()),
    url(r'^api/devices/', views.FCMDeviceAuthorizedViewSet.as_view(
        {
            'get': 'list',
            'post': 'create',
            'put': 'update'
        }
    )),
    url(r'^api/faq/$', views.FAQList.as_view()),

    url(r'^backtory/download/$', views.backtory_download_webhook),
]
