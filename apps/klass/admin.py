from django.contrib import admin
from .models import Class, ClassStudentMembership, ClassStudentMembershipRequest


# Register your models here.

class ClassAdmin(admin.ModelAdmin):
    list_display = ('title', 'school_name', 'gender', 'grade', 'owner', 'std_count', 'create_date')

    readonly_fields = ('std_count',)

    def std_count(self, obj):
        return obj.students.count()


class ClassStudentMembershipAdmin(admin.ModelAdmin):
    list_display = ('klass', 'student', 'joined_date', 'join_method')


class ClassStudentMembershipRequestAdmin(admin.ModelAdmin):
    list_display = ('klass', 'student', 'request_date', 'join_method')


admin.site.register(Class, ClassAdmin)
admin.site.register(ClassStudentMembership, ClassStudentMembershipAdmin)
admin.site.register(ClassStudentMembershipRequest, ClassStudentMembershipRequestAdmin)
