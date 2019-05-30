from django.conf.urls import url

from . import views

app_name = 'app.content'

urlpatterns = [
    url(r'^$', views.ContentList.as_view()),
    url(r'^(?P<content_id>[0-9]+)/$', views.ContentDetail.as_view()),
    url(r'^(?P<content_id>[0-9]+)/seen/$', views.SeenContent.as_view()),
    url(r'^(?P<content_id>[0-9]+)/share/$', views.ShareContent.as_view()),
    url(r'^seen-all/$', views.SeenAllContent.as_view()),
]
