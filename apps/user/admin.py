from django.contrib import admin
from .models import User, MobileVerificationCode, MobileResetCode


class UserAdmin(admin.ModelAdmin):
    list_display = ('username', 'first_name', 'last_name', 'gender', 'is_active', 'create_date')


class MobileVerificationCodeAdmin(admin.ModelAdmin):
    pass


class MobileResetCodeAdmin(admin.ModelAdmin):
    pass


admin.site.register(User, UserAdmin)
admin.site.register(MobileVerificationCode, MobileVerificationCodeAdmin)
admin.site.register(MobileResetCode, MobileResetCodeAdmin)
