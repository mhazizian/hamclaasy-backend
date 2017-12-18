from rest_framework import serializers

from apps.post.models import Post
from apps.user.serializers import BaseUserSerializer


class PostSerializer(serializers.ModelSerializer):
    writer = BaseUserSerializer(many=False, read_only=True)

    class Meta:
        model = Post
        fields = ('id', 'title', 'description', 'type', 'create_date', 'seen_count', 'writer', 'klass', 'emoji_count')
        read_only_fields = ('id', 'create_date', 'writer', 'klass', 'emoji_count')

        extra_kwargs = {'type': {'write_only': True}}
