from django.conf.urls import url

from apps.tasks import views

app_name = 'app.task'

urlpatterns = [
    url(r'^teacher/class/(?P<class_id>[0-9]+)/$', views.ClassTaskListCreate.as_view()),
    url(r'^teacher/task/(?P<task_id>[0-9]+)/student/(?P<student_id>[0-9]+)/$', views.TaskStudentUpdate.as_view()),
    url(r'^teacher/task/(?P<task_id>[0-9]+)/result/$', views.SubmitTaskResult.as_view()),
    url(r'^teacher/task/(?P<task_id>[0-9]+)/$', views.TasksRetrieveUpdateDestroy.as_view()),

    url(r'^parent/(?P<student_id>[0-9]+)/$', views.ChildTaskList.as_view())

]
