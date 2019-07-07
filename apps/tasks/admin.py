from django.contrib import admin
from apps.my_admin.admin import admin_site

from apps.tasks.models import Task, TaskStudent


class TaskAdmin(admin.ModelAdmin):
    list_display = ('title', 'book_name', 'description', 'create_date', 'creator',)


class TaskStudentAdmin(admin.ModelAdmin):
    list_display = ('id', 'task', 'student', 'student_task_status')


admin_site.register(Task, TaskAdmin)
admin_site.register(TaskStudent, TaskStudentAdmin)