from django.conf.urls import url

from . import views

urlpatterns = [
    url(r'^class/(?P<class_id>[0-9]+)/$', views.TeacherPerClassConversationList.as_view()),
    url(r'^child/(?P<child_id>[0-9]+)/$', views.ParentPerChildConversationList.as_view()),

    url(r'^(?P<conversation_id>[0-9]+)/$', views.MessageList.as_view()),
    url(r'^(?P<conversation_id>[0-9]+)/see/$', views.SeeConversation.as_view()),
    url(r'^(?P<conversation_id>[0-9]+)/detail/$', views.ConversationDetail.as_view()),

    url(r'^send-group-message/(?P<class_id>[0-9]+)/$', views.GroupMessage.as_view()),


    # url(r'^new-message/$', views.FirstMessage.as_view()),
    # url(r'^teacher/$', views.TeacherConversationList.as_view()),
    # url(r'^parent/$', views.ParentConversationList.as_view()),

]
