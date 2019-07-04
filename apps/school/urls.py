from django.conf.urls import url

from . import views

app_name = 'app.school'

urlpatterns = [

    # school info by OAuth and Recaptcha
    url(r'^info/(?P<join_code>[0-9A-Za-z%٠١٢٣۴۵۶٧٨٩۰۱۲۳۷۸۹]+)/web/$', views.SchoolJoinCodeInfoWithRecaptcha.as_view()),
    url(r'^info/(?P<join_code>[0-9A-Za-z%٠١٢٣۴۵۶٧٨٩۰۱۲۳۷۸۹]+)/android/$', views.SchoolJoinCodeInfoWithOAuth.as_view()),

    # for teacher to join class to school by OAuth and Recaptcha
    url(r'^teacher/join-class/(?P<join_code>[0-9A-Za-z%٠١٢٣۴۵۶٧٨٩۰۱۲۳۷۸۹]+)/web/$', views.ClassJoinSchoolByJoinCodeWithRecaptcha.as_view()),
    url(r'^teacher/join-class/(?P<join_code>[0-9A-Za-z%٠١٢٣۴۵۶٧٨٩۰۱۲۳۷۸۹]+)/android/$', views.ClassJoinSchoolByJoinCodeWithOAuth.as_view()),
    url(r'^teacher/join-request/(?P<class_id>[0-9]+)/cancel/$', views.ClassJoinSchoolCancel.as_view()),

    # school
    url(r'^manager/$', views.SchoolListCreate.as_view()),
    url(r'^manager/school/(?P<school_id>[0-9]+)/$', views.SchoolUpdateDestroy.as_view()),
    url(r'^manager/school/(?P<school_id>[0-9]+)/detail/$', views.SchoolRetrieve.as_view()),
    url(r'^manager/school/(?P<school_id>[0-9]+)/join-requests/$', views.JoinRequestList.as_view()),
    url(r'^manager/join-request/(?P<join_request_id>[0-9]+)/$', views.JoinRequestDeclineAccept.as_view()),
    url(r'^manager/school/(?P<school_id>[0-9]+)/classes/$', views.SchoolClasses.as_view()),
    url(r'^manager/class/(?P<class_id>[0-9]+)/$', views.ManagerSchoolClassDetail.as_view()),

]
