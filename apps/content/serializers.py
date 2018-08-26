from rest_framework import serializers
from apps.content.models import Content


class ContentSerializer(serializers.ModelSerializer):
    has_seen = serializers.SerializerMethodField(read_only=True)

    def get_has_seen(self, content):
        user = self.context['request'].user
        return Content.objects.all().filter(seen_users=user).exists()

    class Meta:
        model = Content
        fields = (
            'id', 'type', 'has_seen', 'title', 'create_date',
            'visited_count', 'description_summery', 'icon', 'cover'
        )
        read_only_fields = ('id', 'description_summery', 'cover', 'has_seen')


class ContentDetailSerializer(serializers.ModelSerializer):
    has_seen = serializers.SerializerMethodField(read_only=True)

    def get_has_seen(self, content):
        user = self.context['request'].user
        return Content.objects.all().filter(seen_users=user).exists()

    class Meta:
        model = Content
        fields = (
            'id', 'type', 'has_seen', 'title', 'description', 'create_date',
            'link', 'files_link', 'visited_count', 'icon', 'cover'
        )
        read_only_fields = ('id', 'files_link', 'cover', 'has_seen')


class ShareContentSerializer(serializers.Serializer):
    class_ids = serializers.ListField(write_only=True, default=[])
