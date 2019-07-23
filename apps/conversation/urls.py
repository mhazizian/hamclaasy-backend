from django.conf.urls import url

from . import views

app_name = 'app.conversation'

urlpatterns = [
    url(r'^class/(?P<class_id>[0-9]+)/$', views.TeacherPerClassConversationList.as_view()),
    url(r'^child/(?P<child_id>[0-9]+)/$', views.ParentPerChildConversationList.as_view()),

    url(r'^manager/class/(?P<class_id>[0-9]+)/$', views.ManagerClassConversation.as_view()),
    url(r'^manager/school/(?P<school_id>[0-9]+)/$', views.ManagerSchoolClassesConversation.as_view()),
    url(r'^message/(?P<message_id>[0-9]+)/$', views.MessageDetail.as_view()),

    url(r'^(?P<conversation_id>[0-9]+)/$', views.MessageList.as_view()),
    url(r'^(?P<conversation_id>[0-9]+)/see/$', views.SeeConversation.as_view()),
    url(r'^(?P<conversation_id>[0-9]+)/parent/detail/$', views.ConversationDetail.as_view()),
    url(r'^(?P<conversation_id>[0-9]+)/teacher/detail/$', views.ConversationTeacherDetail.as_view()),

    url(r'^send-group-message/class/(?P<class_id>[0-9]+)/$', views.GroupMessage.as_view()),
]
