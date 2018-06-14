from django.contrib import admin

from apps.my_admin.admin import admin_site
from .models import Badge, UserBadge, GroupBadge


# Register your models here.

class BadgeAdmin(admin.ModelAdmin):
    list_display = ('title', 'klass', 'creator', 'count_of_assignment', 'create_date')
    search_fields = ['creator__username',]
    raw_id_fields = ('creator', 'klass')

    readonly_fields = ('count_of_assignment',)

    def count_of_assignment(self, obj):
        return str(obj.assigned_badges.count())


class UserBadgeAdmin(admin.ModelAdmin):
    list_display = ('user', 'badge', 'klass', 'group', 'assign_date')
    search_fields = ['creator__username', ]
    raw_id_fields = ('badge', 'klass', 'group')


class GroupBadgeAdmin(admin.ModelAdmin):
    list_display = ('badge', 'group', 'assign_date')
    search_fields = ['creator__username', ]
    raw_id_fields = ('badge', 'group')


admin_site.register(Badge, BadgeAdmin)
admin_site.register(UserBadge, UserBadgeAdmin)
admin_site.register(GroupBadge, GroupBadgeAdmin)
