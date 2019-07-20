from django.conf.urls import url

from . import views

app_name = 'app.klass'

urlpatterns = [
    url(r'^teacher/$', views.TeacherClassListCreate.as_view()),
    url(r'^teacher/(?P<class_id>[0-9]+)/$', views.TeacherClassDetail.as_view()),
    url(r'^teacher/(?P<class_id>[0-9]+)/co-teacher/$', views.CoTeacherListCreateView.as_view()),
    url(r'^teacher/(?P<class_id>[0-9]+)/co-teacher/(?P<co_teacher_id>[0-9]+)/$', views.CoTeacherDetailView.as_view()),
    url(r'^teacher/(?P<class_id>[0-9]+)/student/$', views.CreateStudentView.as_view()),
    url(r'^teacher/(?P<class_id>[0-9]+)/student/(?P<student_id>[0-9]+)/$', views.StudentDetail.as_view()),

    url(r'^teacher/(?P<class_id>[0-9]+)/student/(?P<student_id>[0-9]+)/profile/$', views.StudentProfile.as_view()),
    url(r'^teacher/(?P<class_id>[0-9]+)/student/(?P<student_id>[0-9]+)/test-profile/$', views.StudentProfileTest.as_view()),
    url(r'^teacher/(?P<class_id>[0-9]+)/student/(?P<student_id>[0-9]+)/badges/$', views.StudentBadges.as_view()),
    url(r'^teacher/(?P<class_id>[0-9]+)/student/(?P<student_id>[0-9]+)/notes/$', views.StudentNotes.as_view()),
    url(r'^teacher/(?P<class_id>[0-9]+)/student/(?P<student_id>[0-9]+)/groups/$', views.StudentGroups.as_view()),
    url(r'^teacher/(?P<class_id>[0-9]+)/student/(?P<student_id>[0-9]+)/tasks/$', views.StudentTasks.as_view()),

    url(r'^teacher/(?P<class_id>[0-9]+)/unread-count/$', views.TeacherClassUnreadCount.as_view()),
    url(r'^teacher/(?P<class_id>[0-9]+)/school-status/$', views.ClassSchoolStatus.as_view()),
    url(r'^teacher/class/(?P<class_id>[0-9]+)/feed/$', views.TeacherFeed.as_view()),
    url(r'^teacher/post/(?P<post_id>[0-9]+)/pin/$', views.UpdateOrDeletePinnedPost.as_view()),
    url(r'^teacher/class/(?P<class_id>[0-9]+)/pin-post/$', views.RetrievePinnedPost.as_view()),
    url(r'^teacher/(?P<class_id>[0-9]+)/post-statistic/$', views.TeacherStatisticPost.as_view()),

    url(r'^student/$', views.StudentClassList.as_view()),
    url(r'^student/(?P<class_id>[0-9]+)/$', views.StudentClassDetail.as_view()),
    url(r'^student/join/$', views.StudentJoinClassRequest.as_view()),

    url(r'^parent/childes/(?P<child_id>[0-9]+)/$', views.ParentClassList.as_view()),
    url(r'^parent/(?P<class_id>[0-9]+)/$', views.ParentClassDetail.as_view()),
    url(r'^parent/(?P<class_id>[0-9]+)/childes-info/$', views.ParentChildesInClassInfo.as_view()),

    # url(r'^parent/invite-code/(?P<invite_code>[0-9A-Za-z]+)/$', views.InviteCodeInfo.as_view()),
    # TODO : remove persian digits from following endpoints:
    url(r'^parent/invite-code/(?P<invite_code>[0-9A-Za-z%٠١٢٣۴۵۶٧٨٩۰۱۲۳۷۸۹]+)/web/$', views.InviteCodeInfoWithRecaptcha.as_view()),
    url(r'^parent/invite-code/(?P<invite_code>[0-9A-Za-z%٠١٢٣۴۵۶٧٨٩۰۱۲۳۷۸۹]+)/android/$', views.InviteCodeInfoWithOAuth.as_view()),

    url(r'^parent/join/by-info/$', views.ParentJoinClassByChildInfo.as_view()),
    url(r'^parent/join/by-id/$', views.ParentJoinClassByChildId.as_view()),

    url(r'^(?P<class_id>[0-9]+)/student/(?P<student_id>[0-9]+)/$', views.ClassDetailPerStudent.as_view()),

    url(r'^grade-info/$', views.ClassGrades.as_view()),
]
