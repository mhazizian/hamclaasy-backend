from django.contrib import admin

from apps.my_admin.admin import admin_site
from .models import UserDevice


class UserDeviceAdmin(admin.ModelAdmin):
    pass


admin_site.register(UserDevice, UserDeviceAdmin)
