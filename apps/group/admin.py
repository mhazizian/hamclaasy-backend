from django.contrib import admin
from .models import Group, GroupMembership


# Register your models here.

class GroupAdmin(admin.ModelAdmin):
    list_display = ('title', 'klass', 'creator', 'member_count', 'create_date')


class GroupMembershipAdmin(admin.ModelAdmin):
    list_display = ('user', 'group', 'joined_date')


admin.site.register(Group, GroupAdmin)
admin.site.register(GroupMembership, GroupMembershipAdmin)
