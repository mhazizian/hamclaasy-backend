from rest_framework import serializers

from apps.user.serializers import BaseUserSerializer
from .models import Group


class GroupSerializer(serializers.ModelSerializer):
    creator = BaseUserSerializer(many=False, read_only=True)
    members = BaseUserSerializer(many=True, read_only=True)

    class Meta:
        model = Group
        fields = ('id', 'title', 'klass', 'create_date', 'creator', 'members')
        read_only_fields = ('id', 'creator', 'create_date', 'members',)


class GroupAdminSerializer(serializers.ModelSerializer):
    creator = BaseUserSerializer(many=False, read_only=True)
    members = BaseUserSerializer(many=True, read_only=True)

    class Meta:
        model = Group
        fields = ('id', 'title', 'klass', 'create_date', 'creator', 'members')
        read_only_fields = ('id', 'creator', 'klass', 'create_date')


class GroupMembershipSerializer(serializers.Serializer):
    user_id = serializers.IntegerField(label='User id', required=True, write_only=True)
