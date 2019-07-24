from rest_framework import serializers
from django.contrib.auth import get_user_model
from rest_framework.serializers import raise_errors_on_nested_writes
from rest_framework.utils import model_meta

from apps.file.models import File
from apps.user.models import User
from apps.user.signals import new_user

from django.db.models import Q

from utils import exc
from utils.recaptcha import GoogleRecaptchaSerializer


class BaseUserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ('id', 'first_name', 'last_name', 'gender', 'image_link',)
        read_only_fields = ('image_link',)


class BaseUserPhoneSerializer(BaseUserSerializer):
    class Meta:
        model = BaseUserSerializer.Meta.model
        fields = BaseUserSerializer.Meta.fields + ('mobile',)
        read_only_fields = BaseUserSerializer.Meta.read_only_fields + ('mobile',)


class StudentInConversationSerializer(BaseUserSerializer):
    class Meta:
        model = get_user_model()
        fields = BaseUserSerializer.Meta.fields + ('father_id', 'mother_id')
        read_only_fields = BaseUserSerializer.Meta.read_only_fields + ('father_id', 'mother_id')


class ChildSerializer(BaseUserSerializer):
    image_uuid = serializers.CharField(write_only=True, default=None)
    new_story_count = serializers.SerializerMethodField(read_only=True)
    new_announcement_count = serializers.SerializerMethodField(read_only=True)
    new_message_count = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model = get_user_model()
        fields = BaseUserSerializer.Meta.fields + (
            'image_uuid', 'new_story_count', 'new_announcement_count', 'new_message_count', 'banner_link'
        )
        read_only_fields = BaseUserSerializer.Meta.read_only_fields + (
            'image_uuid', 'new_story_count', 'new_announcement_count', 'new_message_count', 'banner_link'
        )

    def get_new_story_count(self, child):
        user = self.context['request'].user
        return child.new_story_count_for_parent(user)

    def get_new_announcement_count(self, child):
        user = self.context['request'].user
        return child.new_announcement_count_for_parent(user)

    def get_new_message_count(self, child):
        user = self.context['request'].user
        return child.new_message_count_for_parent(user)

    def create(self, validated_data):
        parent = validated_data['parent']
        child = parent.create_child(**validated_data)
        return child

    def update(self, instance, validated_data):
        # TODO : refactor this func.
        common_data_with_classes_is_changed = False

        raise_errors_on_nested_writes('update', self, validated_data)
        info = model_meta.get_field_info(instance)

        for attr, value in validated_data.items():
            if attr == 'image_uuid' and validated_data['image_uuid']:
                instance.image = File.get_by_uuid(uuid=validated_data['image_uuid'])
                common_data_with_classes_is_changed = False
                continue

            if attr in info.relations and info.relations[attr].to_many:
                field = getattr(instance, attr)
                field.set(value)
            else:
                setattr(instance, attr, value)

        instance.save(common_data_with_classes_is_changed=common_data_with_classes_is_changed)
        return instance


class UserSerializer(BaseUserSerializer):
    image_uuid = serializers.CharField(write_only=True)

    def update(self, instance, validated_data):
        common_data_with_classes_is_changed = False
        instance_image_is_changed = False

        raise_errors_on_nested_writes('update', self, validated_data)
        info = model_meta.get_field_info(instance)

        for attr, value in validated_data.items():
            if attr == 'image_uuid' and (not instance_image_is_changed):
                instance.image = File.get_by_uuid(uuid=value)
                common_data_with_classes_is_changed = True
                continue

            if attr == 'gender' and value != instance.gender:
                children = User.objects.filter(
                    Q(mother=instance) | Q(father=instance)).distinct()
                for child in children:
                    if child.mother and child.father:
                        raise exc.CantChangeGenderExeption
                    continue
                if value == 'M':
                    children.update(father=instance, mother=None)
                else:
                    children.update(mother=instance, father=None)

                if (not validated_data['image_uuid']) or (instance.image.uuid == validated_data['image_uuid']):
                    image = User.objects.get_rnd_image(gender=value, is_student=instance.is_student)
                    instance.image = image
                    instance_image_is_changed = True
                setattr(instance, attr, value)
                # updating child mother/father field too .
                continue

            if attr in info.relations and info.relations[attr].to_many:
                field = getattr(instance, attr)
                field.set(value)
            elif attr == 'is_teacher':
                setattr(instance, attr, value)
                if instance.is_teacher and (not instance.owned_classes.filter(is_test_class=True).exists()):
                    new_user.send(sender=self.__class__, user=instance, is_created=False)
            else:
                setattr(instance, attr, value)

        instance.save(common_data_with_classes_is_changed=common_data_with_classes_is_changed)
        return instance

    class Meta:
        model = get_user_model()
        fields = BaseUserSerializer.Meta.fields + (
            'mobile', 'is_teacher', 'is_parent', 'is_manager', 'image_uuid', 'is_busy',
            'user_guide_seen_state', 'new_content_count', 'has_rated_in_bazaar', 'invite_link'
        )
        read_only_fields = BaseUserSerializer.Meta.read_only_fields + ('mobile', 'new_content_count', 'invite_link')


class ProfileSerializer(BaseUserSerializer):
    class Meta:
        model = User
        fields = BaseUserSerializer.Meta.fields + (
            'mobile', 'is_teacher', 'is_parent', 'is_manager', 'is_busy',
            'user_guide_seen_state', 'new_content_count',
            'invite_link'
        )
        read_only_fields = BaseUserSerializer.Meta.read_only_fields + ('mobile', 'new_content_count', 'invite_link')


class SignUpSerializer(serializers.ModelSerializer):
    code = serializers.CharField(max_length=10, write_only=True)
    image_uuid = serializers.CharField(write_only=True)

    class Meta:
        model = get_user_model()
        fields = ('id', 'mobile', 'password', 'first_name', 'last_name',
                  'gender', 'is_teacher', 'is_parent', 'is_manager', 'code', 'image_link', 'is_busy', 'image_uuid')
        read_only_fields = ('image_link',)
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
    father = BaseUserPhoneSerializer(many=False)
    mother = BaseUserPhoneSerializer(many=False)

    class Meta:
        model = get_user_model()
        fields = BaseUserSerializer.Meta.fields + ('mother', 'father')
        read_only_fields = BaseUserSerializer.Meta.read_only_fields + ('mother', 'father')


class UserUnreadCountSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = (
            'new_content_count',
        )


class ChildUnreadCountSerializer(serializers.ModelSerializer):
    new_story_count = serializers.SerializerMethodField(read_only=True)
    new_announcement_count = serializers.SerializerMethodField(read_only=True)
    new_message_count = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model = User
        fields = ('new_story_count', 'new_announcement_count', 'new_message_count')

    def get_new_story_count(self, child):
        user = self.context['request'].user
        return child.new_story_count_for_parent(user)

    def get_new_announcement_count(self, child):
        user = self.context['request'].user
        return child.new_announcement_count_for_parent(user)

    def get_new_message_count(self, child):
        user = self.context['request'].user
        return child.new_message_count_for_parent(user)


class UserGuideStateSerializer(serializers.Serializer):
    seen_status = serializers.BooleanField(default=False)
    type = serializers.CharField(max_length=50)


class UserIdSerializer(serializers.Serializer):
    ids = serializers.ListField(write_only=True)


class ValidateMobileActivationCodeSerializer(serializers.Serializer):
    mobile = serializers.CharField(write_only=True)
    activation_code = serializers.CharField(write_only=True)


class ValidateMobileActivationCodeWithRecapthaSerializer(GoogleRecaptchaSerializer,
                                                         ValidateMobileActivationCodeSerializer):
    pass


class ParentsJoiningSerializer(serializers.ModelSerializer):
    father = serializers.SerializerMethodField(read_only=True)
    mother = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model = User
        fields = ('father', 'mother')

    def get_father(self, student):
        if student.father:
            return True
        return False

    def get_mother(self, student):
        if student.mother:
            return True
        return False
