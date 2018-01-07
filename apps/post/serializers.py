from rest_framework import serializers
from apps.post.models import Post, EMOJI_CHOICES
from apps.user.serializers import BaseUserSerializer


class BasePostSerializer(serializers.ModelSerializer):
    writer = BaseUserSerializer(many=False, read_only=True)
    has_seen = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model = Post
        fields = (
            'id', 'title', 'description', 'create_date', 'writer', 'klass', 'emoji_count', 'has_seen', 'files_link',
        )
        read_only_fields = ('id', 'create_date', 'writer', 'klass', 'emoji_count', 'has_seen')

    def get_has_seen(self, post):
        user = self.context['request'].user
        return post.i_have_seen(user)


class TeacherPostSerializer(BasePostSerializer):
    files_uuid = serializers.ListField(write_only=True)

    class Meta:
        model = Post
        fields = BasePostSerializer.Meta.fields + ('type', 'seen_count', 'files_uuid')
        read_only_fields = BasePostSerializer.Meta.read_only_fields + ('seen_count',)


class ParentPostSerializer(BasePostSerializer):
    class Meta:
        model = Post
        fields = BasePostSerializer.Meta.fields
        read_only_fields = BasePostSerializer.Meta.read_only_fields


class StudentPostSerializer(BasePostSerializer):
    class Meta:
        model = Post
        fields = BasePostSerializer.Meta.fields
        read_only_fields = BasePostSerializer.Meta.read_only_fields


class AddEmojiSerializer(serializers.Serializer):
    emoji = serializers.ChoiceField(choices=EMOJI_CHOICES, required=True)
