from django.contrib.admin import AdminSite
from django.conf.urls import url
from .views import index_view


class MyAdminSite(AdminSite):
    pass


admin_site = MyAdminSite()
