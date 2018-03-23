from django.contrib import admin

from apps.my_admin.admin import admin_site
from .models import File


class FileAdmin(admin.ModelAdmin):
    date_hierarchy = 'create_date'
    search_fields = ['uuid', 'creator__username']


admin_site.register(File, FileAdmin)
