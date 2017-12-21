from rest_framework import serializers
from apps.post.models import Post, EMOJI_CHOICES
from apps.user.serializers import BaseUserSerializer


class BasePostSerializer(serializers.ModelSerializer):
    writer = BaseUserSerializer(many=False, read_only=True)

    class Meta:
        model = Post
        fields = ('id', 'title', 'description', 'create_date', 'writer', 'klass', 'emoji_count')
        read_only_fields = ('id', 'create_date', 'writer', 'klass', 'emoji_count')


class TeacherPostSerializer(serializers.ModelSerializer):
    writer = BaseUserSerializer(many=False, read_only=True)

    class Meta:
        model = Post
        fields = ('id', 'title', 'description', 'type', 'create_date', 'seen_count', 'writer', 'klass', 'emoji_count')
        read_only_fields = ('id', 'create_date', 'writer', 'klass', 'emoji_count')

        # extra_kwargs = {'type': {'write_only': True}}

        # def get_i_have_seen(self, obj):


class ParentPostSerializer(serializers.ModelSerializer):
    writer = BaseUserSerializer(many=False, read_only=True)

    class Meta:
        model = Post
        fields = ('id', 'title', 'description', 'create_date', 'writer', 'klass', 'emoji_count')
        read_only_fields = ('id', 'create_date', 'writer', 'klass', 'emoji_count')


class StudentPostSerializer(serializers.ModelSerializer):
    writer = BaseUserSerializer(many=False, read_only=True)

    class Meta:
        model = Post
        fields = ('id', 'title', 'description', 'create_date', 'writer', 'klass', 'emoji_count')
        read_only_fields = ('id', 'create_date', 'writer', 'klass', 'emoji_count')


class AddEmojiSerializer(serializers.Serializer):
    emoji = serializers.ChoiceField(choices=EMOJI_CHOICES, required=True)
