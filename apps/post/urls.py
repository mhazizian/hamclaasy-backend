from django.conf.urls import url

from . import views

app_name = 'app.post'

urlpatterns = [

    # Teacher
    url(r'^teacher/class/(?P<class_id>[0-9]+)/$', views.TeacherPostList.as_view()),
    url(r'^teacher/(?P<post_id>[0-9]+)/$', views.TeacherPostDetail.as_view()),

    # Parent
    url(r'^parent/class/(?P<class_id>[0-9]+)/$', views.ParentClassPostList.as_view()),
    url(r'^parent/(?P<post_id>[0-9]+)/$', views.ParentPostDetail.as_view()),
    url(r'^parent/child/(?P<child_id>[0-9]+)/$', views.ParentPostsList.as_view()),

    # Student
    url(r'^student/class/(?P<class_id>[0-9]+)/$', views.StudentPostList.as_view()),
    url(r'^student/(?P<post_id>[0-9]+)/$', views.StudentPostDetail.as_view()),

    # Manager
    url(r'^manager/school/(?P<school_id>[0-9]+)/$', views.ManagerSchoolPostList.as_view()),
    url(r'^manager/class/(?P<class_id>[0-9]+)/$', views.ManagerListOrCreatPost.as_view()),
    url(r'^manager/(?P<post_id>[0-9]+)/$', views.ManagerPostDetail.as_view()),

    url(r'^add/emoji/(?P<post_id>[0-9]+)/$', views.AddEmojiPost.as_view()),

    url(r'^see/(?P<post_id>[0-9]+)/$', views.SeePost.as_view()),
    url(r'^see/$', views.SeePostView.as_view()),

    url(r'^like/(?P<post_id>[0-9]+)/$', views.LikePost.as_view()),
]
