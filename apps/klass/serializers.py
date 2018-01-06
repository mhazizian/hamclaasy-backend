from rest_framework import serializers
from .models import Class
from apps.user.serializers import StudentSerializer, BaseUserSerializer


class TeacherClassSerializer(serializers.ModelSerializer):
    owner = BaseUserSerializer(many=False, read_only=True)

    class Meta:
        model = Class
        fields = ('id', 'title', 'grade', 'create_date', 'invite_code',
                  'gender', 'owner', 'students_count', 'pending_students_count')
        read_only_fields = ('id', 'owner', 'create_date', 'invite_code',
                            'students_count', 'pending_students_count')


class TeacherClassDetailSerializer(serializers.ModelSerializer):
    students = serializers.SerializerMethodField(read_only=True)
    pending_students = StudentSerializer(many=True, read_only=True)
    owner = BaseUserSerializer(many=False, read_only=True)

    def get_students(self, klass):
        return klass.get_students_info()

    class Meta:
        model = Class
        fields = (
            'id', 'title', 'grade', 'create_date', 'invite_code', 'gender', 'owner', 'students', 'pending_students')

        read_only_fields = ('id', 'owner', 'create_date', 'invite_code',)


class StudentClassSerializer(serializers.ModelSerializer):
    owner = BaseUserSerializer(many=False, read_only=True)

    class Meta:
        model = Class
        fields = ('id', 'title', 'grade', 'create_date', 'gender', 'owner',)

        read_only_fields = ('id', 'title', 'grade', 'create_date', 'gender', 'owner',)


class ParentClassSerializer(serializers.ModelSerializer):
    owner = BaseUserSerializer(many=False, read_only=True)

    class Meta:
        model = Class
        fields = ('id', 'title', 'grade', 'create_date', 'gender', 'owner', 'students_count')

        read_only_fields = ('id', 'title', 'grade', 'create_date', 'gender', 'owner', 'students_count')


class JoinClassSerializer(serializers.Serializer):
    invite_code = serializers.CharField(label='Invite code for Class', max_length=10)


class ClassStudentSerializer(serializers.Serializer):
    pass
