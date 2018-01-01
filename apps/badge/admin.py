from django.contrib import admin
from .models import Badge, UserBadge


# Register your models here.

class BadgeAdmin(admin.ModelAdmin):
    list_display = ('title', 'klass', 'creator', 'count_of_assignment', 'create_date')

    readonly_fields = ('count_of_assignment',)

    def count_of_assignment(self, obj):
        return str(obj.assigned_badges.count())


class UserBadgeAdmin(admin.ModelAdmin):
    list_display = ('user', 'badge', 'klass', 'group', 'assign_date')


admin.site.register(Badge, BadgeAdmin)
admin.site.register(UserBadge, UserBadgeAdmin)
