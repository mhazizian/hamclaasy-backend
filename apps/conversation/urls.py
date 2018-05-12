from django.conf.urls import url

from . import views

urlpatterns = [
    url(r'^teacher/$', views.TeacherConversationList.as_view()),
    url(r'^teacher/class/(?P<class_id>[0-9]+)/$', views.TeacherPerClassConversationList.as_view()),

    url(r'^parent/$', views.ParentConversationList.as_view()),
    url(r'^parent/child/(?P<child_id>[0-9]+)/$', views.ParentPerChildConversationList.as_view()),

    url(r'^(?P<conversation_id>[0-9]+)/$', views.MessageList.as_view()),
    url(r'^(?P<conversation_id>[0-9]+)/detail/$', views.ConversationDetail.as_view()),
    url(r'^(?P<conversation_id>[0-9]+)/see/$', views.SeeConversaion.as_view()),
    url(r'^new-message/$', views.FirstMessage.as_view()),

    url(r'^send-group-message/$', views.GroupMessage.as_view()),

]
