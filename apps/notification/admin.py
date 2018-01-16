from django.contrib import admin
from .models import UserDevice


class UserDeviceAdmin(admin.ModelAdmin):
    pass


admin.site.register(UserDevice, UserDeviceAdmin)
