from django.conf.urls import url

from . import views

app_name = 'app.school'

urlpatterns = [
    url(r'^info/(?P<join_code>[0-9A-Za-z%٠١٢٣۴۵۶٧٨٩۰۱۲۳۷۸۹]+)/web/$', views.SchoolJoinCodeInfoWithRecaptcha.as_view()),
    url(r'^info/(?P<join_code>[0-9A-Za-z%٠١٢٣۴۵۶٧٨٩۰۱۲۳۷۸۹]+)/android/$', views.SchoolJoinCodeInfoWithOAuth.as_view()),
    url(r'^join-class/(?P<join_code>[0-9A-Za-z%٠١٢٣۴۵۶٧٨٩۰۱۲۳۷۸۹]+)/web/$', views.ClassJoinSchoolByJoinCodeWithRecaptcha.as_view()),
    url(r'^join-class/(?P<join_code>[0-9A-Za-z%٠١٢٣۴۵۶٧٨٩۰۱۲۳۷۸۹]+)/android/$', views.ClassJoinSchoolByJoinCodeWithOAuth.as_view())
]
