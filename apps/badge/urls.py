from django.conf.urls import url

from . import views

app_name = 'app.badge'

urlpatterns = [
    url(r'^class/(?P<class_id>[0-9]+)/$', views.ClassBadgeList.as_view()),
    url(r'^(?P<badge_id>[0-9]+)/$', views.BadgeDetail.as_view()),

    url(r'^class/(?P<class_id>[0-9]+)/student/(?P<student_id>[0-9]+)/$', views.ClassStudentBadgesList.as_view()),
    url(r'^class/(?P<class_id>[0-9]+)/student/(?P<student_id>[0-9]+)/count/$', views.ClassStudentBadgesCount.as_view()),

    url(r'^group/(?P<group_id>[0-9]+)/$', views.GroupBadgesList.as_view()),
    url(r'^group/(?P<group_id>[0-9]+)/count/$', views.GroupBadgesCount.as_view()),

    url(r'^parent/child/(?P<child_id>[0-9]+)/badge-list/$', views.ClassBadgeForParentList.as_view()),
    url(r'^parent/child/(?P<child_id>[0-9]+)/$', views.ChildBadgesList.as_view()),

    # TODO: following endpoint is deprecated.
    url(r'^parent/child/(?P<child_id>[0-9]+)/count/$', views.ChildBadgesListCount.as_view()),

    url(r'^parent/child/(?P<child_id>[0-9]+)/count/new/$', views.ChildBadgesListCountNew.as_view()),

    url(r'^parent/child/(?P<child_id>[0-9]+)/with-detail/$', views.ChildBadgesWithBadgeInfoList.as_view()),
]
