from django.contrib import admin
from django.db import models
from django.forms import TextInput, Textarea
from django.utils.html import format_html

from apps.my_admin.admin import admin_site
from apps.user.managers import hash_password
from .models import User, ActivationCode, MobileResetCode, UserInvitations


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


def conversation_list_to_html(conversations):
    s = ""
    for conversation in conversations:
        s += '<li style="list-style-type: square;">' \
             '<a href="/admin/conversation/conversation/{id}/change/"> {caption}</a> ' \
             'message_count : {message_count}' \
             '</li>'.format(
            id=str(conversation.id),
            caption=str(conversation),
            message_count=conversation.messages.count(),
        )

    if s == "":
        return "بدون مکالمه"

    return format_html(
        '<ul>' + s + '</ul>'
    )


class UserAdmin(admin.ModelAdmin):
    date_hierarchy = 'create_date'
    search_fields = ['username', 'first_name', 'last_name']
    list_display = ('detail_link', 'username', 'first_name', 'last_name', 'gender',
                    'is_student', 'create_date', 'last_login')

    list_filter = ('is_parent', 'is_teacher', 'is_student', 'last_login', 'create_date')
    raw_id_fields = ('mother', 'father')

    fieldsets = (
        (None, {
            'fields': (
                'username', 'first_name', 'last_name',
                'gender', 'mobile', 'create_date', 'last_login',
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
            'fields': ('joined_classes', 'mother', 'father', 'conversations'),
            'description': '<h3>اطلاعات مرتبط با این کاربر به عنوان دانش‌آموز</h3>',
        }),
        ('Advanced options', {
            'classes': ('collapse',),
            'fields': (
                'id', 'is_active', 'is_staff', 'is_superuser',
                'has_new_password', 'password', 'groups', 'image', 'user_permissions', 'email', 'mother',
                'father', 'last_login',
                'new_story_count_for_mother', 'new_story_count_for_father',
                'new_announcement_count_for_mother', 'new_announcement_count_for_father',
                'new_message_count_for_mother', 'new_message_count_for_father', 'new_content_count',
                'user_guide_seen_state', 'friend_invite_code', 'score'

            ),
        }),
    )
    readonly_fields = (
        'image_view', 'childes_info', 'id', 'created_classes',
        'joined_classes', 'teacher_conversation', 'parent_conversation',
        'create_date', 'last_login', 'conversations'
    )

    formfield_overrides = {
        models.CharField: {'widget': TextInput(attrs={'size': '30'})},
    }

    def save_model(self, request, obj, form, change):
        if obj and obj.id and ('password' in form.changed_data):
            form.instance.password = hash_password(obj.create_date, form.instance.password)
            form.instance.has_new_password = True

        super().save_model(request, obj, form, change)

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

    def conversations(self, obj):
        return conversation_list_to_html(obj.conversations.all())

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


class UserInvitationsAdmin(admin.ModelAdmin):
    pass


class ActivationCodeAdmin(admin.ModelAdmin):
    search_fields = ['identity', '_code']
    list_display = ('identity', '_code', 'is_used', 'produced_count', 'create_date')


class MobileResetCodeAdmin(admin.ModelAdmin):
    search_fields = ['identity', '_code']


admin_site.register(User, UserAdmin)
admin_site.register(UserInvitations, UserInvitationsAdmin)
admin_site.register(ActivationCode, ActivationCodeAdmin)
admin_site.register(MobileResetCode, MobileResetCodeAdmin)
