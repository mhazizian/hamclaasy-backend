from django.contrib import admin
from .models import User, ActivationCode, MobileResetCode


class UserAdmin(admin.ModelAdmin):
    list_display = ('username', 'first_name', 'last_name', 'gender',
                    'is_active', 'is_student', 'create_date')


class ActivationCodeAdmin(admin.ModelAdmin):
    pass


class MobileResetCodeAdmin(admin.ModelAdmin):
    pass


admin.site.register(User, UserAdmin)
admin.site.register(ActivationCode, ActivationCodeAdmin)
admin.site.register(MobileResetCode, MobileResetCodeAdmin)
