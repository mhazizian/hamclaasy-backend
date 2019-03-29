from rest_framework import serializers
from django.conf import settings
from rest_framework.fields import SerializerMethodField
from rest_framework.serializers import raise_errors_on_nested_writes
from rest_framework.utils import model_meta

from apps.conversation.models import ConversationMembers, Conversation
from apps.file.models import File
from apps.school.models import School
from apps.user.models import GENDER_CHOICES, User
from utils import exc
from .models import Class, ClassStudentMembership, ClassCoTeacherMembership, CO_TEACHER_PERMISSIONS
from apps.user.serializers import BaseUserSerializer
from django.conf import settings


class ClassUnreadCountSerializer(serializers.ModelSerializer):
    class Meta:
        model = Class
        fields = ('new_message_count',)
        read_only_fields = ('new_message_count',)


class ClassBasicInfoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Class
        fields = (
            'id', 'title', 'school_name', 'grade',
            'grade_caption', 'gender', 'image_link', 'owner_id'
        )
        read_only_fields = (
            'id', 'title', 'school_name', 'grade',
            'grade_caption', 'gender', 'image_link', 'owner_id'
        )


class SchoolInfoSerializerLocal(serializers.ModelSerializer):
    manager = BaseUserSerializer()

    class Meta:
        model = School
        fields = (
            'id', 'name', 'province', 'manager',
        )


class TeacherClassSerializer(serializers.ModelSerializer):
    owner = BaseUserSerializer(many=False, read_only=True)
    image_uuid = serializers.CharField(write_only=True)
    school = SchoolInfoSerializerLocal()

    class Meta:
        model = Class
        fields = (
            'id', 'title', 'school_name', 'school', 'description', 'grade', 'create_date',
            'gender', 'students_count', 'pending_students_count', 'owner',
            'image_link', 'image_uuid', 'grade_caption', 'new_message_count', 'banner_link',
        )
        read_only_fields = (
            'id', 'school', 'owner', 'create_date', 'students_count', 'pending_students_count',
            'image_link', 'grade_caption', 'new_message_count', 'banner_link',
        )


class TeacherClassDetailSerializer(serializers.ModelSerializer):
    students = serializers.SerializerMethodField(read_only=True)
    owner = BaseUserSerializer(many=False, read_only=True)
    image_uuid = serializers.CharField(write_only=True)

    def get_students(self, klass):
        return klass.get_students_info()

    def update(self, instance, validated_data):
        # TODO : refactor this func.
        raise_errors_on_nested_writes('update', self, validated_data)
        info = model_meta.get_field_info(instance)

        for attr, value in validated_data.items():
            if attr == 'image_uuid':
                try:
                    image = File.objects.get(uuid=validated_data['image_uuid'])
                except File.DoesNotExist:
                    raise exc.FileNotFoundException
                instance.image = image
                continue

            if attr in info.relations and info.relations[attr].to_many:
                field = getattr(instance, attr)
                field.set(value)
            else:
                setattr(instance, attr, value)

        instance.save()

        return instance

    class Meta:
        model = Class
        fields = (
            'id', 'title', 'school_name', 'school', 'description', 'grade', 'create_date', 'gender',
            'owner', 'students', 'image_link', 'image_uuid', 'grade_caption', 'new_message_count',
            'banner_link'
        )

        read_only_fields = (
            'id', 'owner', 'school', 'create_date', 'grade_caption', 'new_message_count', 'banner_link'
        )


class ManagerClassDetailSerializer(TeacherClassDetailSerializer):
    co_teachers = BaseUserSerializer(many=True, read_only=True)

    class Meta:
        model = Class
        fields = TeacherClassDetailSerializer.Meta.fields + (
            'co_teachers',
        )
        read_only_fields = TeacherClassDetailSerializer.Meta.read_only_fields + (
            'co_teachers',
        )


class StudentClassSerializer(serializers.ModelSerializer):
    class Meta:
        model = Class
        fields = ('id', 'title', 'school_name', 'description', 'grade', 'create_date', 'gender',
                  'image_link', 'grade_caption')

        read_only_fields = ('id', 'title', 'school_name', 'description', 'grade', 'create_date', 'gender',
                            'image_link', 'grade_caption')


class ParentClassSerializer(serializers.ModelSerializer):
    class Meta:
        model = Class
        fields = ('id', 'title', 'school_name', 'description', 'grade', 'create_date', 'gender',
                  'image_link', 'grade_caption', 'owner_id', 'banner_link')

        read_only_fields = ('id', 'title', 'school_name', 'description', 'grade', 'create_date', 'gender',
                            'image_link', 'grade_caption', 'owner_id', 'banner_link')


class CreateStudentSerializer(serializers.Serializer):
    image_link = serializers.CharField(read_only=True)
    invite_code = serializers.CharField(read_only=True)
    mother_id = serializers.IntegerField(allow_null=True, read_only=True)
    father_id = serializers.IntegerField(allow_null=True, read_only=True)
    id = serializers.IntegerField(read_only=True, source='student_id')

    first_name = serializers.CharField(max_length=settings.USER_FIRST_NAME_MAX_LENGTH, required=True)
    last_name = serializers.CharField(max_length=settings.USER_LAST_NAME_MAX_LENGTH, required=True)

    gender = serializers.ChoiceField(choices=GENDER_CHOICES, allow_blank=True, required=False, default=None)
    mother_mobile = serializers.CharField(
        max_length=settings.USER_MOBILE_MAX_LENGTH,
        required=False,
        default=None,
        allow_blank=True,
        allow_null=True
    )
    father_mobile = serializers.CharField(
        max_length=settings.USER_MOBILE_MAX_LENGTH,
        required=False,
        default=None,
        allow_blank=True,
        allow_null=True
    )

    def create(self, validated_data):
        return ClassStudentMembership.objects.create_student(**validated_data)

    def update(self, instance, validated_data):
        pass

    # def get_image_link(self, obj):
    #     return obj.image.link


class CoTeacherMembershipSerializer(serializers.ModelSerializer):
    mobile_number = serializers.CharField(max_length=settings.USER_MOBILE_MAX_LENGTH, write_only=True)
    co_teacher = BaseUserSerializer(many=False, read_only=True)

    class Meta:
        model = ClassCoTeacherMembership
        exclude = ('klass',)

    def create(self, validated_data):
        mobile_number = validated_data['mobile_number']
        klass = validated_data['klass']
        teacher = klass.owner
        probable_co_teacher = User.objects.all().filter(mobile=mobile_number)

        if probable_co_teacher.exists():
            if teacher == probable_co_teacher.first():
                raise exc.ForbiddenSelfBeingCoTeacher
            if not probable_co_teacher.first().is_teacher:
                raise exc.UserIsNotTeacherException
            if probable_co_teacher.first() in klass.co_teachers.all():
                raise exc.CoTeacherAlreadyAddedToClass
        else:
            raise exc.UserNotFoundException

        del validated_data['mobile_number']

        if validated_data['conversation_access_permission']:
            add_to_conversation(klass=klass, user=probable_co_teacher.first())

        return ClassCoTeacherMembership.objects.create(
            co_teacher=probable_co_teacher.first(),
            **validated_data
        )

    def update(self, instance, validated_data):
        if not instance.conversation_access_permission and \
                validated_data['conversation_access_permission']:
            add_to_conversation(klass=instance.klass, user=instance.co_teacher)

        elif instance.conversation_access_permission and \
                not validated_data['conversation_access_permission']:
            Conversation.objects.delete_klass_co_teacher_conversation(
                co_teacher=instance.co_teacher,
                klass=instance.klass
            )

        return super().update(instance, validated_data)


class CoTeacherPermissionsSerializer(serializers.ModelSerializer):
    class Meta:
        model = ClassCoTeacherMembership
        fields = CO_TEACHER_PERMISSIONS


class CoTeacherSerializer(serializers.ModelSerializer):
    mobile_number = serializers.CharField(max_length=settings.USER_MOBILE_MAX_LENGTH, write_only=True)
    id = serializers.IntegerField(read_only=True)
    co_teacher_membership_id = serializers.IntegerField(read_only=True)
    first_name = serializers.CharField(max_length=settings.USER_FIRST_NAME_MAX_LENGTH, read_only=True)
    last_name = serializers.CharField(max_length=settings.USER_LAST_NAME_MAX_LENGTH, read_only=True)
    gender = serializers.CharField(max_length=1, read_only=True)
    image_link = serializers.CharField(max_length=1000, read_only=True)
    permissions = CoTeacherPermissionsSerializer()

    class Meta:
        model = ClassCoTeacherMembership
        exclude = ('klass', 'co_teacher')

    def create(self, validated_data):
        mobile_number = validated_data['mobile_number']
        klass = validated_data['klass']
        teacher = klass.owner
        probable_co_teacher = User.objects.all().filter(mobile=mobile_number)

        if probable_co_teacher.exists():
            if teacher == probable_co_teacher.first():
                raise exc.ForbiddenSelfBeingCoTeacher
            if not probable_co_teacher.first().is_teacher:
                raise exc.UserIsNotTeacherException
            if probable_co_teacher.first() in klass.co_teachers.all():
                raise exc.CoTeacherAlreadyAddedToClass
        else:
            raise exc.UserNotFoundException

        del validated_data['mobile_number']

        if validated_data['permissions']['conversation_access_permission']:
            add_to_conversation(klass=klass, user=probable_co_teacher.first())

        instance = ClassCoTeacherMembership.objects.create(
            co_teacher=probable_co_teacher.first(),
            **validated_data['permissions'],
            klass=validated_data['klass'],
        )
        del validated_data['klass']

        return serializer_data(instance)

    def update(self, instance, validated_data):
        if not instance.conversation_access_permission and \
                validated_data['permissions']['conversation_access_permission']:
            add_to_conversation(klass=instance.klass, user=instance.co_teacher)

        elif instance.conversation_access_permission and \
                not validated_data['permissions']['conversation_access_permission']:
            Conversation.objects.delete_klass_co_teacher_conversation(
                co_teacher=instance.co_teacher,
                klass=instance.klass
            )

        super().update(instance, validated_data['permissions'])

        return serializer_data(instance)


def serializer_data(instance):
    data = {
        'first_name': instance.co_teacher.first_name,
        'last_name': instance.co_teacher.last_name,
        'gender': instance.co_teacher.gender,
        'image_link': instance.co_teacher.image_link,
        'id': instance.co_teacher.id,
        'co_teacher_membership_id': instance.id,
        'permissions': get_co_teacher_permissions(instance)
    }
    return data


def get_co_teacher_permissions(co_teacher_membership):
    permissions = {
        p: getattr(co_teacher_membership, p) for p in CO_TEACHER_PERMISSIONS
    }
    return permissions


def add_to_conversation(klass, user):
    for conversation in Conversation.objects.filter(klass_id=klass.id):
        ConversationMembers.objects.create(
            conversation=conversation,
            user=user,
            create_join_message=True
        )


class StudentInfoSerializer(serializers.ModelSerializer):
    class Meta:
        model = ClassStudentMembership
        fields = (
            'student_id', 'first_name', 'last_name', 'gender', 'mother_id', 'father_id', 'mother_mobile',
            'father_mobile', 'invite_code', 'image_link')
        read_only_fields = ('student_id', 'mother_id', 'father_id', 'image_link')


class ClassInviteCodeSerializer(serializers.ModelSerializer):
    klass = ClassBasicInfoSerializer(many=False, read_only=True)
    klass_owner = BaseUserSerializer(many=False, read_only=True)

    class Meta:
        model = ClassStudentMembership
        fields = ('first_name', 'last_name', 'gender', 'klass', 'klass_owner')
        read_only_fields = fields


class ParentJoinClassSerializer(serializers.Serializer):
    invite_code = serializers.CharField(label='Invite code for Class', max_length=10)

    first_name = serializers.CharField(max_length=settings.USER_FIRST_NAME_MAX_LENGTH, required=True)
    last_name = serializers.CharField(max_length=settings.USER_LAST_NAME_MAX_LENGTH, required=True)
    gender = serializers.ChoiceField(choices=GENDER_CHOICES, required=True)
    image_uuid = serializers.CharField(allow_blank=True, default=None, required=False)


class ParentJoinClassByIdSerializer(serializers.Serializer):
    invite_code = serializers.CharField(label='Invite code for Class', max_length=10)
    child_id = serializers.IntegerField(required=True)


# Serializers used for old API:

class JoinClassSerializer(serializers.Serializer):
    invite_code = serializers.CharField(label='Invite code for Class', max_length=10)


class ClassStudentSerializer(serializers.Serializer):
    pass
