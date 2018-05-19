from django.contrib import admin

from apps.my_admin.admin import admin_site
from .models import Group, GroupMembership


# Register your models here.

class GroupAdmin(admin.ModelAdmin):
    list_display = ('title', 'klass', 'creator', 'member_count', 'create_date')
    raw_id_fields = ('klass', 'creator')


class GroupMembershipAdmin(admin.ModelAdmin):
    list_display = ('user', 'group', 'joined_date')


admin_site.register(Group, GroupAdmin)
admin_site.register(GroupMembership, GroupMembershipAdmin)
