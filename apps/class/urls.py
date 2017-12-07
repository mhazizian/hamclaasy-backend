from django.conf.urls import url

from . import views

urlpatterns = [
    url(r'^teacher$', views.ClassList.as_view()),
    url(r'^teacher/(?P<pk>[0-9]+)', views.ClassDetail.as_view()),
]
