from rest_framework import serializers

from apps.user.serializers import BaseUserSerializer
from apps.klass.serializers import ClassBasicInfoSerializer
from apps.tasks.models import Task, TaskStudent
from apps.user.models import User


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
    klass = ClassBasicInfoSerializer(read_only=True)

    class Meta:
        model = Task
        fields = (
            'id', 'title', 'book_name', 'task_expired', 'celery_task_id', 'expiration_date',
            'description', 'create_date', 'creator', 'klass')
        read_only_fields = ('create_date',)


class TaskSerializer(BasicTaskSerializer):
    students = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model = BasicTaskSerializer.Meta.model
        fields = BasicTaskSerializer.Meta.fields + ('students',)

    def get_students(self, task):
        students = task.students.all()
        return TaskUserSerializer(students, many=True, context={'task_id': task.id}).data


class TaskStudentSerializer(serializers.ModelSerializer):
    class Meta:
        model = TaskStudent
        fields = ('task', 'student', 'student_task_status')
        read_only_fields = ('task', 'student')
