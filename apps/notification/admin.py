from django.contrib import admin

from apps.my_admin.admin import admin_site
from .models import MulticastNotification


class MulticastNotificationAdmin(admin.ModelAdmin):
    pass


admin_site.register(MulticastNotification, MulticastNotificationAdmin)
