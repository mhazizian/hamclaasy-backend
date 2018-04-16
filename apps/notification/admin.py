from django.contrib import admin
from apps.my_admin.admin import admin_site
from .models import MulticastNotification


class MulticastNotificationAdmin(admin.ModelAdmin):
    date_hierarchy = 'create_date'
    search_fields = ['title', 'body', 'creator__username']
    list_display = ('title', 'creator', 'create_date')


admin_site.register(MulticastNotification, MulticastNotificationAdmin)
