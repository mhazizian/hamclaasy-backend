from .models import Conversation, Message
from django.contrib import admin


# Register your models here.

class ConversationAdmin(admin.ModelAdmin):
    list_display = ('teacher', 'parent', 'teacher_unread_message_count',
                    'parent_unread_message_count', 'message_count')
    readonly_fields = ('message_count',)

    def message_count(self, obj):
        return obj.messages.count()


class MessageAdmin(admin.ModelAdmin):
    list_display = ('conversation', 'text', 'create_date', 'sender')


admin.site.register(Conversation, ConversationAdmin)
admin.site.register(Message, MessageAdmin)
