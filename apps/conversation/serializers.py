from rest_framework import serializers
from apps.klass.models import Class
from apps.conversation.models import ConversationMembers
from apps.conversation.models import Conversation, Message
from apps.klass.serializers import ParentClassSerializer
from apps.user.serializers import StudentInConversationSerializer, BaseUserSerializer
from django.conf import settings


class ConversationSerializer(serializers.ModelSerializer):
    student = StudentInConversationSerializer(many=False, read_only=True)
    klass = ParentClassSerializer(many=False, read_only=True)
    unread_count = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model = Conversation
        fields = ('id', 'student', 'klass',
                  'last_message', 'last_message_time',
                  'mother_last_seen_date', 'father_last_seen_date',
                  'unread_count')

    def get_unread_count(self, conversation):
        user = self.context['request'].user
        return conversation.unread_count(user)


class ConversationTeacherDetailSerializer(serializers.ModelSerializer):
    student = StudentInConversationSerializer(many=False, read_only=True)
    klass = ParentClassSerializer(many=False, read_only=True)
    members = BaseUserSerializer(many=True, read_only=True)
    unread_count = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model = Conversation
        fields = ('id', 'student', 'klass',
                  'last_message', 'last_message_time',
                  'mother_last_seen_date', 'father_last_seen_date',
                  'unread_count', 'members')

    def get_unread_count(self, conversation):
        user = self.context['request'].user
        return conversation.unread_count(user)


class MessageSerializer(serializers.ModelSerializer):
    is_mine = serializers.SerializerMethodField(read_only=True)
    sender = BaseUserSerializer(many=False, read_only=True)
    file_uuid = serializers.CharField(write_only=True, allow_blank=True, default=None)
    type_code = serializers.IntegerField(allow_null=False, default=1)

    class Meta:
        model = Message
        fields = ('id', 'text', 'create_date', 'is_mine', 'sender', 'is_system_message', 'is_deleted', 'file_data', 'file_uuid', 'type_code')
        read_only_fields = ('create_date', 'is_mine', 'sender', 'is_system_message', 'is_deleted', 'file_data', 'type_code')

    def get_is_mine(self, message):
        if self.context and ('request' in self.context):
            user = self.context['request'].user
            return message.is_mine(user)
        return None


class GroupMessageSerializer(serializers.Serializer):
    text = serializers.CharField(max_length=settings.MESSAGE_TEXT_MAX_LENGTH, default=None)
    students_id = serializers.ListField(write_only=True)
    type_code = serializers.IntegerField(allow_null=False, default=1)


class SimpleConversationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Conversation
        fields = "__all__"


# class MessageSerializerNew(serializers.ModelSerializer):
#     conversation = SimpleConversationSerializer(many=False,read_only=True)
#     class Meta:
#         model = Message
#         fields = (
#             'id',
#             'conversation',
#             'text'
#             )

class klassserializer(serializers.ModelSerializer):
    class Meta:
        model = Class
        fields = "__all__"


class SimpleMessageSerializer(serializers.ModelSerializer):
    class Meta:
        model = Message
        fields = ('id', 'text', 'is_deleted', 'is_system_message')


class ConversationSerializerNew(serializers.ModelSerializer):
    message = serializers.SerializerMethodField(read_only=True)
    klass = klassserializer(many=False, read_only=True)
    student = StudentInConversationSerializer(many=False, read_only=True)
    members = BaseUserSerializer(many=False, read_only=True)

    class Meta:
        model = Conversation
        fields = (
            'id',
            'klass',
            'student',
            'last_message',
            'last_message_time',
            'members',
            'mother_last_seen_date',
            'father_last_seen_date',
            'message'
        )

    def get_message(self, conversation):
        if self.context and ('request' in self.context):
            user = self.context['request'].user
        else:
            user = None
        conversation_members = ConversationMembers.objects.get(conversation=conversation, user=user)
        message = Message.objects.filter(
            conversation=conversation,
            create_date__gt=conversation_members.last_seen_date
        )
        if message.exists():
            message_serilizer = SimpleMessageSerializer(message, many=True)
            return message_serilizer.data
        else:
            return False
