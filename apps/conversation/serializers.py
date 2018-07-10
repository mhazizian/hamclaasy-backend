from rest_framework import serializers

from apps.conversation.models import Conversation, Message
from apps.klass.serializers import ClassBasicInfoSerializer
from apps.user.serializers import BaseUserSerializer, BaseUserSerializerWithBusyStatus
from django.conf import settings


class ConversationSerializer(serializers.ModelSerializer):
    student = BaseUserSerializer(many=False, read_only=True)
    klass = ClassBasicInfoSerializer(many=False, read_only=True)
    unread_count = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model = Conversation
        fields = ('id', 'student', 'klass',
                  'last_message', 'last_message_time',
                  'unread_count')

    def get_unread_count(self, conversation):
        user = self.context['request'].user
        return conversation.unread_count(user)


class MessageSerializer(serializers.ModelSerializer):
    is_mine = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model = Message
        fields = ('id', 'text', 'create_date', 'is_mine', 'sender', 'is_edited')
        read_only_fields = ('create_date', 'is_mine', 'sender', 'is_edited')

    def get_is_mine(self, message):
        user = self.context['request'].user
        return message.is_mine(user)


class GroupMessageSerializer(serializers.Serializer):
    text = serializers.CharField(max_length=settings.MESSAGE_TEXT_MAX_LENGTH, default=None)
    students_id = serializers.ListField(write_only=True)
