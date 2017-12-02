from django.contrib import admin
from .models import User, PhoneNumber


class UserAdmin(admin.ModelAdmin):
    list_display = ('username', 'first_name', 'last_name', 'gender', 'is_active', 'create_date')


class PhoneNumberAdmin(admin.ModelAdmin):
    list_display = ('phone_number', 'code', 'sent_date', 'is_registered')


admin.site.register(User, UserAdmin)
admin.site.register(PhoneNumber, PhoneNumberAdmin)
