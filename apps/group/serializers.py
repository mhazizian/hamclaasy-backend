from rest_framework import serializers
from rest_framework.generics import get_object_or_404

from apps.user.models import User
from apps.user.serializers import BaseUserSerializer
from apps.badge.serializers import BadgeCountsForStudentSerializer
from .models import Group


class GroupDetailSerializer(serializers.ModelSerializer):
    creator = BaseUserSerializer(many=False, read_only=True)
    members = BaseUserSerializer(many=True, read_only=True)
    badges_by_count = BadgeCountsForStudentSerializer(many=True, read_only=True)
    updated_members = serializers.ListField(write_only=True)

    class Meta:
        model = Group
        fields = ('id', 'title', 'klass', 'create_date', 'creator', 'members',
                  'badges_by_count', 'taken_badges_count', 'updated_members')
        read_only_fields = ('id', 'creator', 'create_date', 'members',
                            'badges_by_count', 'klass', 'taken_badges_count')


class GroupListSerializer(serializers.ModelSerializer):
    creator = BaseUserSerializer(many=False, read_only=True)
    recent_members = BaseUserSerializer(many=True, read_only=True)
    new_members = serializers.ListField(write_only=True)

    class Meta:
        model = Group
        fields = ('id', 'title', 'klass', 'create_date', 'creator',
                  'recent_members', 'member_count', 'new_members',
                  'taken_badges_count')
        read_only_fields = ('id', 'creator', 'klass', 'create_date',
                            'member_count', 'taken_badges_count')

    def create(self, validated_data):
        ModelClass = self.Meta.model
        group = ModelClass.create(**validated_data)
        for student_id in validated_data['new_members']:
            user = get_object_or_404(
                User.objects.all(),
                id=student_id,
            )
            group.add_member(user)
        return group


class GroupMembershipSerializer(serializers.Serializer):
    user_id = serializers.IntegerField(label='User id', required=True, write_only=True)


class TeacherGroupSerializer(serializers.Serializer):
    creator = BaseUserSerializer(many=False, read_only=True)
    members = BaseUserSerializer(many=True, read_only=True)

    class Meta:
        model = Group
        fields = ('id', 'title', 'create_date', 'creator', 'members',
                  'badges_by_count', 'taken_badges_count')
