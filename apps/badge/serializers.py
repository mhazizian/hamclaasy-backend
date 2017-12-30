from rest_framework import serializers
from .models import Badge, UserBadge
from apps.user.serializers import BaseUserSerializer


class BadgeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Badge
        fields = ('id', 'title', 'klass', 'creator')
        read_only_fields = ('id', 'creator',)


class BadgeRelationSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserBadge
        fields = ('user', 'badge', 'klass', 'group', 'assigner')
        read_only_fields = ('id', 'assigner', 'klass', )
