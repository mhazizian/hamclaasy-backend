from django.utils.translation import ugettext_lazy as _

from apps.my_admin.admin import admin_site
from .models import Content
from django.contrib import admin


# Register your models here.

class ContentAdmin(admin.ModelAdmin):
    date_hierarchy = 'create_date'
    search_fields = []
    list_display = ('type', 'title', 'create_date', 'visited_count')

    fieldsets = (
        (None, {
            'fields': (
                'type', 'title', 'description',
                'link', 'visited_count', 'create_date',
            )
        }),
        ('Notification', {
            'classes': ('collapse',),
            'fields': (
                'has_notification', 'notification_title',
                'notification_body', 'notification_audience'
            ),
            'description': '<h3>پنل ارسال اعلانات:</h3>',
        }),
        ('Advanced options', {
            'classes': ('collapse',),
            'fields': (
                'files', 'seen_users', 'id'
            ),
        }),
    )

    readonly_fields = ('id', 'create_date', 'visited_count', 'seen_users')

    def id(self, obj):
        return obj.id


admin_site.register(Content, ContentAdmin)
