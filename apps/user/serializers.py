from rest_framework import serializers
from django.contrib.auth import get_user_model
from django.contrib.auth.models import User, Group

from apps.user.models import ActivationCode


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = get_user_model()
        fields = ('id', 'mobile', 'first_name', 'last_name', 'gender',
                  'is_teacher', 'is_parent')


class BaseUserSerializer(serializers.ModelSerializer):
    class Meta:
        model = get_user_model()
        fields = ('id', 'first_name', 'last_name')


class StudentSerializer(serializers.ModelSerializer):
    parent = BaseUserSerializer(many=False)

    class Meta:
        model = get_user_model()
        fields = ('id', 'first_name', 'last_name', 'parent')


class SignUpSerializer(serializers.ModelSerializer):
    code = serializers.CharField(max_length=10, write_only=True)

    class Meta:
        model = get_user_model()
        fields = ('id', 'mobile', 'password', 'first_name', 'last_name', 'gender',
                  'is_teacher', 'is_parent', 'code', )
        extra_kwargs = {'password': {'write_only': True}}

    def create(self, validated_data):
        user = get_user_model().signup(**validated_data)
        return user


class GroupSerializer(serializers.HyperlinkedModelSerializer):
    class Meta:
        model = Group
        fields = ('url', 'name')
