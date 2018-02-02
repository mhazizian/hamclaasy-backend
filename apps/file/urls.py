from django.conf.urls import url

from . import views

urlpatterns = [
    url(r'^class/(?P<class_id>[0-9]+)/$', views.UploadToClassView.as_view()),
    url(r'^class/test/(?P<class_id>[0-9]+)/$', views.UploadToClassView2.as_view()),
    url(r'^public/$', views.UploadPublicFileView.as_view()),
    url(r'^public/user-avatars-male/$', views.UserAvatarsMaleView.as_view()),
    url(r'^public/user-avatars-female/$', views.UserAvatarsFeMaleView.as_view()),
    url(r'^public/class-images-male/$', views.ClassImagesMaleView.as_view()),
    url(r'^public/class-images-female/$', views.ClassImagesFemaleView.as_view()),
    url(r'^public/badge-images/$', views.BadgeImagesView.as_view()),
    url(r'^public/icons/$', views.PublicIconsView.as_view()),
]
