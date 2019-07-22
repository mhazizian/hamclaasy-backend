from rest_framework import serializers
from apps.post.models import Post, EMOJI_CHOICES, MAX_LIKE_COUNT_FOR_USER
from apps.user.serializers import BaseUserSerializer
from apps.klass.serializers import ClassBasicInfoSerializer


class BasePostSerializer(serializers.ModelSerializer):
    writer = BaseUserSerializer(many=False, read_only=True)
    has_seen = serializers.SerializerMethodField(read_only=True)
    my_like_count = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model = Post
        fields = (
            'id', 'title', 'description', 'create_date', 'writer', 'klass',
            'emoji_count', 'has_seen', 'files_link', 'my_like_count')
        read_only_fields = ('id', 'create_date', 'writer', 'klass',
                            'emoji_count', 'has_seen', 'my_like_count')

    def get_has_seen(self, post):
        user = self.context['request'].user
        return post.i_have_seen(user)

    def get_my_like_count(self, post):
        user = self.context['request'].user
        return post.my_like_count(user)


class TeacherPostSerializer(BasePostSerializer):
    files_uuid = serializers.ListField(write_only=True, default=[])

    class Meta:
        model = Post
        fields = BasePostSerializer.Meta.fields + (
            'type', 'seen_count', 'files_uuid', 'like_count', 'likes'
        )
        read_only_fields = BasePostSerializer.Meta.read_only_fields + (
            'seen_count', 'like_count', 'likes',
        )


class ParentPostSerializer(BasePostSerializer):
    klass_info = ClassBasicInfoSerializer(read_only=True, many=False)

    # TODO : remove 'klass' field after activating force_update
    class Meta:
        model = Post
        fields = BasePostSerializer.Meta.fields + ('klass_info',)
        read_only_fields = BasePostSerializer.Meta.read_only_fields + ('klass_info',)


class ManagerPostSerializer(BasePostSerializer):
    klass_info = ClassBasicInfoSerializer(read_only=True, many=False)

    class Meta:
        model = Post
        fields = BasePostSerializer.Meta.fields + ('klass_info',)
        read_only_fields = BasePostSerializer.Meta.read_only_fields + ('klass_info',)


class StudentPostSerializer(BasePostSerializer):
    class Meta:
        model = Post
        fields = BasePostSerializer.Meta.fields
        read_only_fields = BasePostSerializer.Meta.read_only_fields


class AddEmojiSerializer(serializers.Serializer):
    emoji = serializers.ChoiceField(choices=EMOJI_CHOICES, required=True)


class LikePostSerializer(serializers.Serializer):
    # TODO : remove 'count' field and delete read_only option for 'like_count' filed
    count = serializers.IntegerField(max_value=MAX_LIKE_COUNT_FOR_USER, required=True, write_only=True)

    like_count = serializers.IntegerField(read_only=True)
    user = BaseUserSerializer(many=False, read_only=True)


class SeePostSerializer(serializers.Serializer):
    post_ids = serializers.ListField(write_only=True, default=[])


class ManagerClassPostSerializer(serializers.ModelSerializer):
    class Meta:
        model = Post
        fields = ('title', 'description', 'type', 'create_date', 'like_count', 'writer', 'klass',)
        read_only_fields = ('create_date', 'like_count', 'writer', 'klass',)

    def create(self, validated_data):
        files_uuid = self.context['request'].data['files_uuid']
        post = Post.objects.create(
            files_uuid=files_uuid,
            **validated_data
        )
        return post
