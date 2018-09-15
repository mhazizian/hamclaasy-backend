from django.conf.urls import url

from . import views

app_name = 'app.file'

urlpatterns = [
    url(r'^class/(?P<class_id>[0-9]+)/$', views.UploadToClassView.as_view()),
    url(r'^conversation/(?P<conversation_id>[0-9]+)/$', views.UploadToConversationView.as_view()),

    url(r'^public/$', views.UploadPublicFileView.as_view()),
    url(r'^public/icons/$', views.PublicIconsView.as_view()),
]
