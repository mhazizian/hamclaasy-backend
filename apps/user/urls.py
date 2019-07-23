from django.conf.urls import url

from . import views

app_name = 'app.user'

urlpatterns = [
    # Registration
    url(r'^already-registered/mobile/(?P<mobile>[1-9][0-9]{3,14})/$',
        views.AlreadyRegisteredView.as_view(), name='already_registered'),

    url(r'^activation-code/mobile/(?P<mobile>[1-9][0-9]{3,14})/$',
        views.MobileActivationCodeView.as_view(), name='activation_code'),

    url(r'^validate-activation-code/$', views.ValidateMobileActivationCodeView.as_view(),
        name='validate_activation_code'),

    url(r'^signup/$', views.SignUpView.as_view(), name='signup'),
    url(r'^reset-password/mobile/(?P<mobile>[1-9]{1}[0-9]{3,14})/$',
        views.MobileResetPasswordCodeView.as_view(), name='reset_password_with_mobile_number'),

    url(r'^reset-password/mobile/$', views.MobileResetPasswordView.as_view(), name='reset_password'),
    url(r'^change-password/$', views.ChangePasswordView.as_view(), name='change_password'),

    # User info
    url(r'^self/$', views.SelfView.as_view(), name='self'),

    url(r'^profile/$', views.ProfileView.as_view(), name='profile'),

    # Parent
    url(r'^parent/childes/$', views.ChildesView.as_view(), name='childs'),
    url(r'^parent/childes/(?P<child_id>[0-9]+)/$', views.ChildesDetail.as_view(), name='specific_child'),

    # Unread counts
    url(r'^unread-count/$', views.UnreadCountView.as_view(), name='unread_count'),
    url(r'^parent/childes/(?P<child_id>[0-9]+)/unread-count/$', views.ChildUnreadCountView.as_view(),
        name='specific_childs_unread_count'),
    url(r'^parent/childes/(?P<child_id>[0-9]+)/unread-count-mismatch/$', views.ParentUnreadCountMismatch.as_view()),

    url(r'^user-guide/$', views.UserGuideModifieView.as_view(), name='user_guide'),
    url(r'^basic-info/$', views.UserInfoView.as_view(), name='basic_info'),
    url(r'^invite-code/(?P<invite_code>[0-9A-Za-z]+)/$', views.invite_friends, name='specific_invite_code'),

    url(r'^parent/childes/(?P<child_id>[0-9]+)/feed/$', views.ParentFeed.as_view())

]
