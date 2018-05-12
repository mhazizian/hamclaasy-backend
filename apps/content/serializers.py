from rest_framework import serializers
from apps.content.models import Content


class ContentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Content
        fields = (
            'id', 'type', 'title', 'create_date',
            'visited_count', 'description_summery', 'icon', 'cover'
        )
        read_only_fields = ('id', 'description_summery', 'cover')


class ContentDetailSerializer(serializers.ModelSerializer):
    class Meta:
        model = Content
        fields = (
            'id', 'type', 'title', 'description', 'create_date',
            'link', 'files_link', 'visited_count', 'icon', 'cover'
        )
        read_only_fields = ('id', 'files_link', 'cover')


class ShareContentSerializer(serializers.Serializer):
    class_ids = serializers.ListField(write_only=True, default=[])
