from rest_framework import serializers
from .models import Class


class ClassSerializer(serializers.ModelSerializer):
    class Meta:
        model = Class
        fields = ('id', 'title', 'create_date', 'invite_code', 'gender', 'owner', 'students',)

        read_only_fields = ('id', 'owner', 'create_date', 'invite_code')
