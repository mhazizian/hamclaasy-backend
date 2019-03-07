from rest_framework import serializers

from apps.school.models import School
from apps.user.serializers import BaseUserSerializer


class SchoolInfoSerializer(serializers.ModelSerializer):
    manager = BaseUserSerializer()

    class Meta:
        model = School
        fields = (
            'id', 'name', 'province', 'manager',
        )


class JoinSchoolSerializer(serializers.Serializer):
    join_code = serializers.CharField(label='Invite code for Class', max_length=10)
    klass_id = serializers.IntegerField(label='Class id')


class SchoolSerializer(serializers.ModelSerializer):
    class Meta:
        model = School
        fields = (
            'id', 'name', 'province', 'city', 'address', 'gender', 'join_code', 'manager',
        )
        read_only_fields = (
            'id', 'manager', 'join_code',
        )
