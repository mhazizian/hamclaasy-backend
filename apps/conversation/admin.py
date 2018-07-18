from django.db import models
from django.forms import Textarea
from django.utils.html import format_html

from apps.my_admin.admin import admin_site
from .models import Conversation, Message, ConversationMembers
from django.contrib import admin


# Register your models here.

class ConversationAdmin(admin.ModelAdmin):
    date_hierarchy = 'last_message_time'
    search_fields = [
        'student__id', 'klass__id'
    ]
    list_display = ('detail_link', 'klass', 'student', 'message_count', 'last_message_time')
    raw_id_fields = ('student', 'klass')

    readonly_fields = (
        'message_count', 'last_message', 'id', 'conversation_student',
        'conversation_klass', 'messages', 'last_message_time'
    )

    fieldsets = (
        (None, {
            'fields': (
                'conversation_student', 'conversation_klass', 'message_count', 'last_message_time'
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
                'student', 'klass', 'last_message', 'id'
            ),
        }),
    )

    def messages(self, obj):
        s = ""
        for message in obj.messages.all().order_by('-create_date'):
            s += '<a href="/admin/conversation/message/{}/change/"> جزییات </a>' \
                 'محتوا: {} </br>'.format(
                str(message.id),
                (
                        '<b style="color : blue">' + message.text + '</b>')) if message.sender == obj.klass.owner else message.text
        if s == "":
            return "بدون پیام"
        return format_html(
            '<ul>' + s + '</ul>'
        )

    def message_count(self, obj):
        return obj.messages.count()

    def conversation_student(self, obj):
        return format_html(
            '<a href="/admin/user/user/{}/change/">{} {}</a>'.format(
                str(obj.student.id),
                obj.student.first_name,
                obj.student.last_name,

            )
        )

    def conversation_klass(self, obj):
        return format_html(
            '<a href="/admin/klass/class/{}/change/">{}</a>'.format(
                str(obj.klass.id),
                obj.klass.caption,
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


class ConversationMembersAdmin(admin.ModelAdmin):
    search_fields = ['conversation__id', 'conversation__klass__id', 'conversation__student__id', 'user__username']
    list_display = ('conversation', 'user', 'unread_count', 'last_seen_date')


admin_site.register(Conversation, ConversationAdmin)
admin_site.register(ConversationMembers, ConversationMembersAdmin)
admin_site.register(Message, MessageAdmin)
