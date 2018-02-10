from django.contrib import admin
from django.db import models
from django.forms import TextInput, Textarea
from django.utils.html import format_html

from apps.my_admin.admin import admin_site
from .models import User, ActivationCode, MobileResetCode


def klass_list_to_html(class_queryset):
    s = ""
    for klass in class_queryset:
        s += '<li style="list-style-type: square;">' \
             '<a href="/admin/klass/class/{id}/change/"> {caption}</a> ' \
             'Student_count: {student_count}' \
             '</li>'.format(
            id=str(klass.id),
            caption=klass.caption,
            student_count=klass.students_count,
        )

    if s == "":
        return "بدون کلاس"

    return format_html(
        '<ul>' + s + '</ul>'
    )


class UserAdmin(admin.ModelAdmin):
    date_hierarchy = 'create_date'
    list_display = ('detail_link', 'username', 'first_name', 'last_name', 'gender',
                    'is_student', 'create_date')

    fieldsets = (
        (None, {
            'fields': (
                'username', 'first_name', 'last_name',
                'gender', 'mobile', 'email', 'create_date', 'last_login',
                'is_teacher', 'is_parent', 'is_student', 'image_view',
            )
        }),
        ('Parent', {
            'classes': ('collapse',),
            'fields': ('childes_info', 'parent_conversation'),
            'description': '<h3>اطلاعات مرتبط با این کاربر به عنوان اولیا</h3>',
        }),
        ('Teacher', {
            'classes': ('collapse',),
            'fields': ('created_classes', 'teacher_conversation'),
            'description': '<h3>اطلاعات مرتبط با این کاربر به عنوان معلم</h3>',
        }),
        ('Student', {
            'classes': ('collapse',),
            'fields': ('joined_classes', 'parent'),
            'description': '<h3>اطلاعات مرتبط با این کاربر به عنوان دانش‌آموز</h3>',
        }),
        ('Advanced options', {
            'classes': ('collapse',),
            'fields': (
                'id', 'is_active', 'is_staff', 'is_superuser',
                'has_new_password', 'groups', 'image', '_parent', 'user_permissions'
            ),
        }),
    )
    readonly_fields = (
        'image_view', 'childes_info', 'id', 'created_classes',
        'joined_classes', 'parent', 'teacher_conversation', 'parent_conversation'
    )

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

    def childes_info(self, obj):
        s = ""
        for child in obj.childes.all():
            s += '<li style="list-style-type: square;">' \
                 '<a href="/admin/user/user/{id}/change/"> {first_name} {last_name} &#09; </a>' \
                 '<b>Class Count</b> :{class_count}' \
                 '</li>'.format(
                id=str(child.id),
                first_name=child.first_name,
                last_name=child.last_name,
                class_count=str(child.joined_classes.count())
            )
        if s == "":
            return "بدون فرزند"
        return format_html(
            '<ul>' + s + '</ul>'
        )

    def teacher_conversation(self, obj):
        s = ""
        for conversation in obj.conversations_as_teacher.all().order_by('-last_message_time'):
            s += '<li style="list-style-type: square;">' \
                 '<a href="/admin/conversation/conversation/{}/change/">مشاهده مکالمه(تعداد پیام ها :{})</a>' \
                 '</li>'.format(
                str(conversation.id),
                conversation.messages.count()
            )
        if s == "":
            return "بدون مکالمه"
        return format_html(
            '<ul>' + s + '</ul>'
        )

    def parent_conversation(self, obj):
        s = ""
        for conversation in obj.conversations_as_parent.all().order_by('-last_message_time'):
            s += '<li style="list-style-type: square;">' \
                 '<a href="/admin/conversation/conversation/{}/change/">مشاهده مکالمه(تعداد پیام ها :{})</a>' \
                 '</li>'.format(
                str(conversation.id),
                conversation.messages.count()
            )
        if s == "":
            return "بدون مکالمه"
        return format_html(
            '<ul>' + s + '</ul>'
        )

    def created_classes(self, obj):
        return klass_list_to_html(obj.owned_classes.all())

    def joined_classes(self, obj):
        return klass_list_to_html(obj.joined_classes.all())

    def parent(self, obj):
        if not obj._parent:
            return "بدون والدین"

        parent = obj._parent
        print(parent.first_name)

        return format_html(
            '<a href="/admin/user/user/{}/change/">{}</a>'.format(
                parent.id,
                parent.username,
            )
        )

    def detail_link(self, obj):
        return format_html(u'<a href="/admin/user/user/%s/change/">مشاهده جزئیات</a>' % obj.id)

    def has_change_permission(self, request, obj=None):
        return (
            request.user.is_superuser
            or (
                request.method in ['GET', 'HEAD']
                and super().has_change_permission(request, obj)
            )
        )


class ActivationCodeAdmin(admin.ModelAdmin):
    pass


class MobileResetCodeAdmin(admin.ModelAdmin):
    pass


from django.contrib.auth.models import Permission, Group
from oauth2_provider.models import AccessToken, RefreshToken, Application, Grant
from fcm_django.models import FCMDevice

admin_site.register(Group)
admin_site.register(Permission)
admin_site.register(AccessToken)
admin_site.register(RefreshToken)
admin_site.register(Application)
admin_site.register(Grant)
admin_site.register(FCMDevice)

admin_site.register(User, UserAdmin)
admin_site.register(ActivationCode, ActivationCodeAdmin)
admin_site.register(MobileResetCode, MobileResetCodeAdmin)
