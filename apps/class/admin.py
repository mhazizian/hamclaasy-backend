from django.contrib import admin
from .models import Class


# Register your models here.

class ClassAdmin(admin.ModelAdmin):
    list_display = ('title', 'gender', 'owner', 'std_count', 'create_date')

    readonly_fields = ('std_count',)

    def std_count(self, obj):
        return obj.students.count()


admin.site.register(Class, ClassAdmin)
