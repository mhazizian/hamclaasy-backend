from django.contrib import admin
from .models import Class, ClassStudentMembership


# Register your models here.

class ClassAdmin(admin.ModelAdmin):
    list_display = ('title', 'gender', 'grade', 'owner', 'std_count', 'create_date')

    readonly_fields = ('std_count',)

    def std_count(self, obj):
        return obj.students.count()


class ClassStudentMembershipAdmin(admin.ModelAdmin):
    list_display = ('kelaas', 'student', 'joined_date', 'join_method')


admin.site.register(Class, ClassAdmin)
admin.site.register(ClassStudentMembership, ClassStudentMembershipAdmin)
