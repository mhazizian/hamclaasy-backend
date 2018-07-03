from django.db import models
from django.forms import Textarea
from django.utils.html import format_html

from apps.my_admin.admin import admin_site
from .models import Conversation, Message_old
from django.contrib import admin


# Register your models here.

class ConversationAdmin(admin.ModelAdmin):
    date_hierarchy = 'last_message_time'
    search_fields = [
        'teacher__username', 'teacher__first_name', 'teacher__last_name',
        'parent__username', 'parent__first_name', 'parent__last_name'
    ]
    list_display = ('detail_link', 'teacher', 'parent', 'message_count', 'last_message_time')
    raw_id_fields = ('teacher', 'parent')

    readonly_fields = (
        'message_count', 'last_message', 'id', 'conversation_teacher',
        'conversation_parent', 'messages', 'last_message_time'
    )

    fieldsets = (
        (None, {
            'fields': (
                'conversation_teacher', 'conversation_parent', 'message_count', 'last_message_time'
            )
        }),
        ('Messages', {
            'classes': ('collapse',),
            'fields': ('messages',),
            'description': '<h3>پیام های این مکالمه  (پیام های آبی رنگ مربوط به معلم هستند)</h3>',
        }),
        ('Advanced options', {
            'classes': ('collapse',),
            'fields': (
                'teacher', 'parent', 'last_message', 'teacher_last_seen_date',
                'parent_last_seen_date', 'teacher_unread_message_count', 'parent_unread_message_count',
                'id'
            ),
        }),
    )

    # parent.short_description = 'پیام های این مکالمه(پایم های آبی رنگ مربوط به معلم هستند)'

    def messages(self, obj):
        s = ""
        for message in obj.messages.all().order_by('-create_date'):
            s += '<a href="/admin/conversation/message/{}/change/"> جزییات </a>' \
                 'محتوا: {} </br>'.format(
                str(message.id),
                message.text if message.sender == obj.parent else ('<b style="color : blue">' + message.text + '</b>')
            )
        if s == "":
            return "بدون پیام"
        return format_html(
            '<ul>' + s + '</ul>'
        )

    def message_count(self, obj):
        return obj.messages.count()

    def conversation_teacher(self, obj):
        return format_html(
            '<a href="/admin/user/user/{}/change/"> {} {} {}</a>'.format(
                str(obj.teacher.id),
                obj.teacher.username,
                obj.teacher.first_name,
                obj.teacher.last_name,

            )
        )

    def conversation_parent(self, obj):
        return format_html(
            '<a href="/admin/user/user/{}/change/"> {} {} {}</a>'.format(
                str(obj.parent.id),
                obj.parent.username,
                obj.parent.first_name,
                obj.parent.last_name,

            )
        )

    def has_change_permission(self, request, obj=None):
        return (
            request.user.is_superuser
            or (
                request.method in ['GET', 'HEAD']
                and super().has_change_permission(request, obj)
            )
        )

    def detail_link(self, obj):
        return format_html(u'<a href="/admin/conversation/conversation/%s/change/">مشاهده جزئیات</a>' % obj.id)


class MessageAdmin(admin.ModelAdmin):
    date_hierarchy = 'create_date'
    search_fields = ['sender__username', 'sender__last_name', 'sender__first_name', 'text']
    list_display = ('conversation', 'text', 'create_date', 'sender')

    readonly_fields = (
        'conversation_detail', 'id', 'writer', 'file_link'
    )

    fieldsets = (
        (None, {
            'fields': (
                'text', 'create_date', 'conversation_detail', 'writer', 'file_link'
            )
        }),
        ('Advanced options', {
            'classes': ('collapse',),
            'fields': (
                'sender', 'file', 'conversation', 'id'
            ),
        }),
    )

    formfield_overrides = {
        models.CharField: {'widget': Textarea(attrs={'rows': 7, 'cols': 120})},
    }

    def writer(self, obj):
        return format_html(
            '<a href="/admin/user/user/{}/change/"> {} {} {}</a>'.format(
                str(obj.sender.id),
                obj.sender.username,
                obj.sender.first_name,
                obj.sender.last_name,

            )
        )

    def file_link(self, obj):
        if not obj.file:
            return 'بدون پرونده'
        return format_html(
            '<a href="{}">{}</a>',
            obj.file.link,
            obj.file.orig_name
        )

    def conversation_detail(self, obj):
        return format_html(
            u'<a href="/admin/conversation/conversation/%s/change/">مشاهده مکالمه</a>' % obj.conversation.id)

    def has_change_permission(self, request, obj=None):
        return (
            request.user.is_superuser
            or (
                request.method in ['GET', 'HEAD']
                and super().has_change_permission(request, obj)
            )
        )


admin_site.register(Conversation, ConversationAdmin)
admin_site.register(Message_old, MessageAdmin)
