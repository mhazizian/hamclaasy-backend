from django.conf.urls import url

from . import views

urlpatterns = [
    url(r'^(?P<class_id>[0-9]+)$', views.UploadToClassView.as_view(),
        name='upload-to-class'),
]
