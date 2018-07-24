from django.conf.urls import url

from . import views

urlpatterns = [
    # Registration
    url(r'^already-registered/mobile/(?P<mobile>[1-9][0-9]{3,14})/$',
        views.AlreadyRegisteredView.as_view()),

    url(r'^activation-code/mobile/(?P<mobile>[1-9][0-9]{3,14})/$',
        views.MobileActivationCodeView.as_view()),

    url(r'^validate-activation-code/$', views.ValidateMobileActivationCodeView.as_view()),

    url(r'^signup/$', views.SignUpView.as_view()),
    url(r'^reset-password/mobile/(?P<mobile>[1-9]{1}[0-9]{3,14})/$',
        views.MobileResetPasswordCodeView.as_view()),

    url(r'^reset-password/mobile/$', views.MobileResetPasswordView.as_view()),
    url(r'^change-password/$', views.ChangePasswordView.as_view()),

    # User info
    url(r'^self/$', views.SelfView.as_view()),
    url(r'^profile/$', views.ProfileView.as_view()),

    # Parent
    url(r'^parent/childes/$', views.ChildesView.as_view()),
    url(r'^parent/childes/(?P<child_id>[0-9]+)/$', views.ChildesDetail.as_view()),

    # Unread counts
    url(r'^unread-count/$', views.UnreadCountView.as_view()),
    url(r'^parent/childes/(?P<child_id>[0-9]+)/unread-count/$', views.ChildUnreadCountView.as_view()),

    url(r'^user-guide/$', views.UserGuideModifieView.as_view()),
    url(r'^basic-info/$', views.UserInfoView.as_view()),

    url(r'^invite-code/(?P<invite_code>[0-9A-Za-z]+)/$', views.invite_friends),

]
