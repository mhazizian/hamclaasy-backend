from django.conf.urls import url

from . import views

app_name = 'app.group'

urlpatterns = [
    url(r'^$', views.GroupList.as_view()),
    url(r'^class/(?P<class_id>[0-9]+)/$', views.ClassGroupList.as_view()),

    url(r'^(?P<group_id>[0-9]+)/$', views.GroupDetail.as_view()),
    url(r'^(?P<group_id>[0-9]+)/admin/$', views.GroupAdminDetail.as_view()),

    url(r'^(?P<group_id>[0-9]+)/membership/$', views.GroupAddMember.as_view()),
    url(r'^(?P<group_id>[0-9]+)/membership/(?P<user_id>[0-9]+)/$', views.GroupMembership.as_view()),
]
