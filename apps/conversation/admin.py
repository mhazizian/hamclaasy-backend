from django.utils.html import format_html

from .models import Conversation, Message
from django.contrib import admin


# Register your models here.

class ConversationAdmin(admin.ModelAdmin):
    list_display = ('detail_link', 'teacher', 'parent', 'message_count', 'last_message_time')
    readonly_fields = ('message_count',)

    def message_count(self, obj):
        return obj.messages.count()

    def detail_link(self, obj):
        return format_html(u'<a href="/admin/conversation/conversation/%s/change/">مشاهده جزئیات</a>' % obj.id)


class MessageAdmin(admin.ModelAdmin):
    list_display = ('conversation', 'text', 'create_date', 'sender')


admin.site.register(Conversation, ConversationAdmin)
admin.site.register(Message, MessageAdmin)
