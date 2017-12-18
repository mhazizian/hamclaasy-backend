from django.conf.urls import url

from . import views

urlpatterns = [
    url(r'^teacher/class/(?P<class_id>[0-9]+)$', views.TeacherPostList.as_view()),
]
