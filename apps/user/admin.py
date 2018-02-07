from django.contrib import admin
from django.db import models
from django.forms import TextInput, Textarea
from django.utils.html import format_html

from .models import User, ActivationCode, MobileResetCode


class UserAdmin(admin.ModelAdmin):
    list_display = ('detail_link', 'username', 'first_name', 'last_name', 'gender',
                    'is_student', 'create_date')

    fieldsets = (
        (None, {
            'fields': (
                'username', 'first_name', 'last_name',
                'gender', 'mobile', 'email', 'create_date', 'last_login', 'is_teacher', 'is_parent',
                'is_student', '_parent', 'image_view'
            )
        }),
        ('Advanced options', {
            'classes': ('collapse',),
            'fields': (
                'password', 'id', 'is_active', 'is_staff', 'is_superuser', 'has_new_password', 'groups', 'image',
            ),
        }),
    )
    readonly_fields = ('id', 'image_view')

    formfield_overrides = {
        models.CharField: {'widget': TextInput(attrs={'size': '30'})},
    }

    def id(self, obj):
        return str(obj.id)

    def image_view(self, obj):
        return format_html(
            '<img src="{}">',
            obj.image.link,
        )

    def detail_link(self, obj):
        return format_html(u'<a href="/admin/user/user/%s/change/">مشاهده جزئیات</a>' % obj.id)


class ActivationCodeAdmin(admin.ModelAdmin):
    pass


class MobileResetCodeAdmin(admin.ModelAdmin):
    pass


admin.site.register(User, UserAdmin)
admin.site.register(ActivationCode, ActivationCodeAdmin)
admin.site.register(MobileResetCode, MobileResetCodeAdmin)
