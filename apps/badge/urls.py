from django.conf.urls import url

from . import views

urlpatterns = [
    url(r'^class/(?P<class_id>[0-9]+)/$', views.ClassBadgeList.as_view()),
    url(r'^class/(?P<class_id>[0-9]+)/student/(?P<student_id>[0-9]+)/$', views.ClassStudentBadgesList.as_view()),
]
