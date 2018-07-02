from rest_framework import serializers
from django.conf import settings
from rest_framework.serializers import raise_errors_on_nested_writes
from rest_framework.utils import model_meta

from apps.file.models import File
from apps.user.models import GENDER_CHOICES
from utils import exc
from .models import Class, ClassStudentMembership
from apps.user.serializers import StudentSerializer, BaseUserSerializer


class ClassBasicInfoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Class
        fields = (
            'id', 'title', 'school_name', 'grade',
            'grade_caption', 'gender', 'image_link',
        )
        read_only_fields = (
            'id', 'title', 'school_name', 'grade',
            'grade_caption', 'gender', 'image_link',
        )


class TeacherClassSerializer(serializers.ModelSerializer):
    # TODO : check whether we can delete 'owner' field or not.
    owner = BaseUserSerializer(many=False, read_only=True)
    image_uuid = serializers.CharField(write_only=True)

    class Meta:
        model = Class
        fields = ('id', 'title', 'school_name', 'description', 'grade', 'create_date', 'invite_code',
                  'gender', 'owner', 'students_count', 'pending_students_count',
                  'image_link', 'image_uuid', 'grade_caption')
        read_only_fields = ('id', 'owner', 'create_date', 'invite_code',
                            'students_count', 'pending_students_count',
                            'image_link', 'grade_caption')


class TeacherClassDetailSerializer(serializers.ModelSerializer):
    students = serializers.SerializerMethodField(read_only=True)
    pending_students = StudentSerializer(many=True, read_only=True)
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
            'id', 'title', 'school_name', 'description', 'grade', 'create_date', 'invite_code', 'gender',
            'owner', 'students', 'pending_students', 'image_link', 'image_uuid', 'grade_caption'
        )

        read_only_fields = ('id', 'owner', 'create_date', 'invite_code', 'grade_caption')


class StudentClassSerializer(serializers.ModelSerializer):
    owner = BaseUserSerializer(many=False, read_only=True)

    class Meta:
        model = Class
        fields = ('id', 'title', 'school_name', 'description', 'grade', 'create_date', 'gender', 'owner',
                  'image_link', 'grade_caption')

        read_only_fields = ('id', 'title', 'school_name', 'description', 'grade', 'create_date', 'gender',
                            'owner', 'image_link', 'grade_caption')


class ParentClassSerializer(serializers.ModelSerializer):
    owner = BaseUserSerializer(many=False, read_only=True)

    class Meta:
        model = Class
        fields = ('id', 'title', 'school_name', 'description', 'grade', 'create_date', 'gender', 'owner',
                  'students_count', 'image_link', 'grade_caption')

        read_only_fields = ('id', 'title', 'school_name', 'description', 'grade', 'create_date', 'gender',
                            'owner', 'students_count', 'image_link', 'grade_caption')


class JoinClassSerializer(serializers.Serializer):
    invite_code = serializers.CharField(label='Invite code for Class', max_length=10)


class ClassStudentSerializer(serializers.Serializer):
    pass


class CreateStudentSerializer(serializers.Serializer):
    first_name = serializers.CharField(max_length=settings.USER_FIRST_NAME_MAX_LENGTH, required=True)
    last_name = serializers.CharField(max_length=settings.USER_LAST_NAME_MAX_LENGTH, required=True)

    gender = serializers.ChoiceField(choices=GENDER_CHOICES, allow_blank=True, required=False, default=None)
    mother_mobile = serializers.CharField(
        max_length=settings.USER_MOBILE_MAX_LENGTH,
        required=False,
        default=None,
        allow_blank=True,
    )
    father_mobile = serializers.CharField(
        max_length=settings.USER_MOBILE_MAX_LENGTH,
        required=False,
        default=None,
        allow_blank=True,
    )

    def create(self, validated_data):
        return ClassStudentMembership.objects.create_student(**validated_data)

    def update(self, instance, validated_data):
        pass
