from rest_framework import serializers

from apps.klass.serializers import TeacherClassSerializer
from apps.school.models import School, JoinRequestSchool
from apps.user.serializers import BaseUserSerializer


class SchoolInfoSerializer(serializers.ModelSerializer):
    manager = BaseUserSerializer()

    class Meta:
        model = School
        fields = (
            'id', 'name', 'province', 'manager',
        )


class JoinRequestSchoolSerializer(serializers.Serializer):
    klass_id = serializers.IntegerField(label='Class id')


class SchoolSerializer(serializers.ModelSerializer):
    class Meta:
        model = School
        fields = (
            'id', 'name', 'province', 'city', 'address', 'gender', 'join_code', 'manager', 'klasses_count', 'banner_link',
        )
        read_only_fields = (
            'id', 'manager', 'join_code', 'klasses_count', 'banner_link',
        )


class JoinRequestManagerSideSerializer(serializers.ModelSerializer):
    school = SchoolInfoSerializer()
    klass = TeacherClassSerializer()

    class Meta:
        model = JoinRequestSchool
        fields = (
            'id', 'school', 'klass',
        )

        read_only_fields = (
            'id', 'school', 'klass',
        )


class JoinRequestAcceptanceSerializer(serializers.Serializer):
    join_request_acceptance = serializers.BooleanField()


class ClassIDSerializer(serializers.Serializer):
    klass_id = serializers.IntegerField()
