from rest_framework import serializers
from apps.content.models import Content


class ContentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Content
        fields = (
            'id', 'type', 'title', 'description', 'create_date',
            'link', 'files_link', 'visited_count',
        )
        read_only_fields = ('id', 'files_link',)


class ContentDetailSerializer(serializers.ModelSerializer):
    class Meta:
        model = Content
        fields = (
            'id', 'type', 'title', 'description', 'create_date',
            'link', 'files_link', 'visited_count',
        )
        read_only_fields = ('id', 'files_link',)
