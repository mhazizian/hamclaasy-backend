from rest_framework import serializers

from apps.conversation.models import Conversation, Message_old
from apps.user.serializers import BaseUserSerializer, BaseUserSerializerWithBusyStatus
from django.conf import settings


class ConversationSerializer(serializers.ModelSerializer):
    teacher = BaseUserSerializerWithBusyStatus(many=False, read_only=True)
    parent = BaseUserSerializer(many=False, read_only=True)
    unread_count = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model = Conversation
        fields = ('id', 'teacher', 'parent',
                  'last_message', 'last_message_time',
                  'teacher_last_seen_date', 'parent_last_seen_date',
                  'teacher_unread_message_count', 'parent_unread_message_count',
                  'unread_count')

    def get_unread_count(self, conversation):
        user = self.context['request'].user
        return conversation.unread_count(user)


class MessageSerializer(serializers.ModelSerializer):
    is_mine = serializers.SerializerMethodField(read_only=True)
    file_uuid = serializers.CharField(write_only=True, allow_blank=True, default=None)

    class Meta:
        model = Message_old
        fields = ('id', 'text', 'file_data', 'create_date', 'file_uuid', 'is_mine')
        read_only_fields = ('file_data', 'create_date', 'is_mine')

    def get_is_mine(self, message):
        user = self.context['request'].user
        return message.is_mine(user)


class FirstMessageGetSerializer(MessageSerializer):
    class Meta:
        model = Message_old
        fields = MessageSerializer.Meta.fields + ('conversation_id',)
        read_only_fields = MessageSerializer.Meta.read_only_fields + ('conversation_id',)

    def get_is_mine(self, message):
        return True


class FirstMessageCreateSerializer(serializers.Serializer):
    text = serializers.CharField(max_length=settings.MESSAGE_TEXT_MAX_LENGTH, required=True)
    file_uuid = serializers.CharField(write_only=True, allow_blank=True)
    teacher_id = serializers.IntegerField(required=True)
    parent_id = serializers.IntegerField(required=True)


class GroupMessageSerializer(serializers.Serializer):
    text = serializers.CharField(max_length=settings.MESSAGE_TEXT_MAX_LENGTH, default=None)
    file_uuid = serializers.CharField(write_only=True, allow_blank=True, default=None)
    parents_id = serializers.ListField(write_only=True)
