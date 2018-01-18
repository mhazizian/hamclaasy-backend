from django.conf.urls import url

from . import views

urlpatterns = [
    url(r'^teacher/$', views.TeacherConversationList.as_view()),
    url(r'^parent/$', views.ParentConversationList.as_view()),
    url(r'^(?P<conversation_id>[0-9]+)/$', views.MessageList.as_view()),
    url(r'^new/$', views.FirstMessage.as_view()),

]
