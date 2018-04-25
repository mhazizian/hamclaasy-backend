from django.conf.urls import url

from . import views

urlpatterns = [
    url(r'^$', views.ContentList.as_view()),
    url(r'^(?P<content_id>[0-9]+)/$', views.ContentDetail.as_view()),
]
