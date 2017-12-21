from django.conf.urls import url, include
from rest_framework import routers

from . import views

router = routers.SimpleRouter()
router.register(r'', views.UserViewSet)
router.register(r'groups', views.GroupViewSet)

urlpatterns = [
    url(r'^', include(router.urls)),
    url(r'^self$', views.SelfView.as_view()),
    url(r'^parent/childes$', views.ChildesView.as_view()),

    url(r'^mobile/(?P<mobile>[0-9]+)$', views.AlreadyRegisteredView.as_view()),
    url(r'^mobile/(?P<mobile>[0-9]+)/verification$', views.MobileVerificationView.as_view()),
    url(r'^signup$', views.SignUpView.as_view()),
]
