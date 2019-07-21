from rest_framework import serializers

from apps.user.serializers import BaseUserSerializer
from apps.tasks.models import Task, TaskStudent
from apps.user.models import User
from apps.klass.serializers import ClassBasicInfoSerializer



class TaskUserSerializer(serializers.ModelSerializer):
    student_task_status = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model = User
        fields = ('id', 'first_name', 'last_name', 'gender', 'image_link', 'student_task_status')
        read_only_fields = ('image_link',)

    def get_student_task_status(self, student):
        task_id = self.context['task_id']
        try:
            status = TaskStudent.objects.get(task_id=task_id, student=student)
            return status.student_task_status
        except TaskStudent.DoesNotExist:
            return False


class BasicTaskSerializer(serializers.ModelSerializer):
    creator = BaseUserSerializer(read_only=True)

    class Meta:
        model = Task
        fields = (
            'id', 'title', 'book_name', 'task_expired', 'expiration_date',
            'description', 'create_date', 'students_done_count', 'creator',)
        read_only_fields = ('create_date', 'students_done_count')


class TaskSerializer(BasicTaskSerializer):
    students = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model = BasicTaskSerializer.Meta.model
        fields = BasicTaskSerializer.Meta.fields + ('students',)

    def get_students(self, task):
        students = task.students.all()
        return TaskUserSerializer(students, many=True, context={'task_id': task.id}).data


class StatisticalTaskSerializer(BasicTaskSerializer):
    class Meta:
        model = BasicTaskSerializer.Meta.model
        fields = BasicTaskSerializer.Meta.fields


class TaskStudentSerializer(serializers.ModelSerializer):
    class Meta:
        model = TaskStudent
        fields = ('task', 'student', 'student_task_status')
        read_only_fields = ('task', 'student')


class TeacherTakSerializer(serializers.ModelSerializer):
    creator = BaseUserSerializer(read_only=True)
    student_task_status = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model = Task
        fields = (
            'id', 'title', 'book_name', 'task_expired', 'expiration_date',
            'description', 'create_date', 'student_task_status', 'creator',)
        read_only_fields = ('create_date',)

    def get_student_task_status(self, task):
        student = self.context['student_id']
        try:
            status = TaskStudent.objects.get(task=task, student=student)
            return status.student_task_status
        except TaskStudent.DoesNotExist:
            return False


class ParentTaskSerializer(TeacherTakSerializer):
    klass = ClassBasicInfoSerializer(many=False, read_only=True)

    class Meta:
        model = TeacherTakSerializer.Meta.model
        fields = TeacherTakSerializer.Meta.fields + ('klass',)
        read_only_fields = TeacherTakSerializer.Meta.read_only_fields
