from rest_framework import serializers

from apps.conversation.models import Conversation
from apps.user.serializers import BaseUserSerializer


class TeacherClassSerializer(serializers.ModelSerializer):
    teacher = BaseUserSerializer(many=False, read_only=True)
    parent = BaseUserSerializer(many=False, read_only=True)
    unread_count = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model = Conversation
        fields = ('id', 'teacher', 'parent', 'last_message', 'teacher_last_seen_date',
                  'parent_last_seen_date', 'unread_count')

    def get_unread_count(self, conversation):
        user = self.context['request'].user
        return conversation.unread_count(user)
