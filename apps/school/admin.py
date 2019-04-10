from django.contrib import admin

from apps.my_admin.admin import admin_site
from .models import School, JoinRequestSchool


# Register your models here.

class SchoolAdmin(admin.ModelAdmin):
    pass


class JoinRequestSchoolAdmin(admin.ModelAdmin):
    pass


admin_site.register(School, SchoolAdmin)
admin_site.register(JoinRequestSchool, JoinRequestSchoolAdmin)
