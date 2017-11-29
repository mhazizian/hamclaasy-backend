from django.conf.urls import url, include
from rest_framework import routers

from . import views

router = routers.SimpleRouter()
router.register(r'', views.UserViewSet)
router.register(r'groups', views.GroupViewSet)

urlpatterns = [
    url(r'^', include(router.urls)),
]
