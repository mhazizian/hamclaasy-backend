from rest_framework import serializers

from apps.user.serializers import BaseUserSerializer
from apps.klass.serializers import ClassBasicInfoSerializer
from apps.task.models import Task, TaskStudent
from apps.user.models import User


class TaskUserSerializer(serializers.ModelSerializer):
    task_status = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model = User
        fields = ('id', 'first_name', 'last_name', 'gender', 'image_link', 'task_status')
        read_only_fields = ('image_link',)

    def get_task_status(self, student):
        task_id = self.context['task_id']
        try:
            status = TaskStudent.objects.get(task_id=task_id, student=student)
            return status.task_status
        except TaskStudent.DoesNotExist:
            return 'NS'


class BasicTaskSerializer(serializers.ModelSerializer):
    creator = BaseUserSerializer(read_only=True)
    klass = ClassBasicInfoSerializer(read_only=True)
    students = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model = Task
        fields = ('id', 'title', 'book_name', 'description', 'create_date', 'creator', 'klass', 'students')

    def get_students(self, task):
        students = task.students.all()
        return TaskUserSerializer(students, many=True, context={'task_id': task.id}).data

#
# class TaskStudentSerializer(BasicTaskSerializer):
#     students = serializers.SerializerMethodField(read_only=True)
#
#     class Meta:
#         model = BasicTaskSerializer.Meta.model
#         fields = BasicTaskSerializer.Meta.fields + ('students',)
#
#     def get_students(self, task):
#         students = User.objects.filter(taskstudent__task__klass=task.klass).distinct()
#         return TaskUserSerializer(students, many=True, context={'task_id': task.id}).data
