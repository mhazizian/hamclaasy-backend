from django.conf.urls import url
from django.contrib.auth import views as auth_views

from . import views
from apps.notification.views import FCMDeviceAuthorizedViewSet

urlpatterns = [
    url(r'^$', views.LoginView.as_view(), name="login"),
    url(r'^logout/$', auth_views.logout, name='logout'),

    url(r'^api/logout/$', views.LogoutView.as_view(), name='logout-test'),
    # url(r'^api/logout/$', views.logout, name='logout-test'),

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
