from rest_framework import serializers
from .models import Badge, UserBadge
from apps.user.serializers import BaseUserSerializer


class BadgeSerializer(serializers.ModelSerializer):
    image_uuid = serializers.CharField(write_only=True)

    class Meta:
        model = Badge
        fields = ('id', 'title', 'klass', 'creator', 'image_link', 'image_uuid')
        read_only_fields = ('id', 'creator', 'klass', 'image_link')


class BadgeRelationForStudentSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserBadge
        fields = ('badge', 'group', 'assigner', 'assign_date')
        read_only_fields = ('id', 'assigner', 'klass', 'assign_date', 'group')


class BadgeRelationForGroupSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserBadge
        fields = ('badge', 'assigner', 'assign_date')
        read_only_fields = ('id', 'assigner', 'klass', 'assign_date', 'user', 'group')


class BadgeCountsForStudentSerializer(serializers.Serializer):
    badge_id = serializers.IntegerField()
    count = serializers.IntegerField()
