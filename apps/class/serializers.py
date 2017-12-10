from rest_framework import serializers
from .models import Class
from apps.user.serializers import StudentSerializer, BaseUserSerializer


class ClassSerializer(serializers.ModelSerializer):
    students = StudentSerializer(many=True, read_only=True)
    owner = BaseUserSerializer(many=False, read_only=True)

    class Meta:
        model = Class
        fields = ('id', 'title', 'create_date', 'invite_code', 'gender', 'owner', 'students',)

        read_only_fields = ('id', 'owner', 'create_date', 'invite_code',)
