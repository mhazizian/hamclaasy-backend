from django.conf.urls import url

from . import views

app_name = 'app.school'

urlpatterns = [
    url(r'^join-code/(?P<join_code>[0-9A-Za-z%٠١٢٣۴۵۶٧٨٩۰۱۲۳۷۸۹]+)/web/$', views.SchoolJoinCodeInfoWithRecaptcha.as_view()),
    url(r'^join-code/(?P<join_code>[0-9A-Za-z%٠١٢٣۴۵۶٧٨٩۰۱۲۳۷۸۹]+)/android/$', views.SchoolJoinCodeInfoWithOAuth.as_view()),


]
