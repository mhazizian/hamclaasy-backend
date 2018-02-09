from django.contrib import admin

from apps.my_admin.admin import admin_site
from .models import File


class FileAdmin(admin.ModelAdmin):
    pass


admin_site.register(File, FileAdmin)
