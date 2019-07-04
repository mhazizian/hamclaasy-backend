from django.conf.urls import url
from . import views

app_name = 'app.note'

urlpatterns = [
    url(r'^class/(?P<class_id>[0-9]+)/student/(?P<student_id>[0-9]+)/$', views.ClassStudentNotesListCreate.as_view()),

    url(r'^note/(?P<note_id>[0-9]+)/$', views.ClassStudentNotesRetrieveUpdateDestroy.as_view()),

    url(r'^student/(?P<student_id>[0-9]+)/$', views.StudentNote.as_view()),

]
