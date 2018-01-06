from django.conf.urls import url

from . import views

urlpatterns = [
    url(r'^public/$', views.UploadPublicFileView.as_view()),
    url(r'^class/(?P<class_id>[0-9]+)/$', views.UploadToClassView.as_view()),
]
