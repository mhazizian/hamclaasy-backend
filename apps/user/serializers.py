from rest_framework import serializers
from django.contrib.auth import get_user_model


class BaseUserSerializer(serializers.ModelSerializer):
    class Meta:
        model = get_user_model()
        fields = ('id', 'first_name', 'last_name', 'gender')


class UserSerializer(BaseUserSerializer):
    class Meta:
        model = get_user_model()
        fields = BaseUserSerializer.Meta.fields + ('mobile', 'is_teacher', 'is_parent')
        read_only_fields = ('mobile',)


class ProfileSerializer(BaseUserSerializer):
    class Meta:
        model = get_user_model()
        fields = BaseUserSerializer.Meta.fields + ('mobile', 'is_teacher', 'is_parent')
        read_only_fields = ('mobile',)


class SignUpSerializer(serializers.ModelSerializer):
    code = serializers.CharField(max_length=10, write_only=True)

    class Meta:
        model = get_user_model()
        fields = ('id', 'mobile', 'password', 'first_name', 'last_name', 'gender',
                  'is_teacher', 'is_parent', 'code',)
        extra_kwargs = {'password': {'write_only': True}}

    def create(self, validated_data):
        user = get_user_model().signup(**validated_data)
        return user


class MobileResetPasswordSerializer(serializers.Serializer):
    mobile = serializers.CharField(max_length=12)
    password = serializers.CharField(max_length=100)
    code = serializers.CharField(max_length=5)


class ChangePasswordSerializer(serializers.Serializer):
    current_password = serializers.CharField(max_length=100)
    new_password = serializers.CharField(max_length=100)


class StudentSerializer(BaseUserSerializer):
    parent = BaseUserSerializer(many=False)

    class Meta:
        model = get_user_model()
        fields = BaseUserSerializer.Meta.fields + ('parent',)
