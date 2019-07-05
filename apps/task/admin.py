from django.contrib import admin
from apps.my_admin.admin import admin_site

from apps.task.models import Task, TaskStudent


class TaskAdmin(admin.ModelAdmin):
    list_display = ('title', 'book_name', 'description', 'create_date', 'creator', 'klass',)


class TaskStudentAdmin(admin.ModelAdmin):
    exclude = []


admin_site.register(Task, TaskAdmin)
admin_site.register(TaskStudent, TaskStudentAdmin)