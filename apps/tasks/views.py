from rest_framework import generics, exceptions, status
from rest_framework.generics import get_object_or_404
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from django.contrib.auth.decorators import login_required

from apps.user.permissions import TeacherPermission, ClassOwnerOrCoTeacherPermission, ParentChildPermission
from apps.user.models import User
from apps.tasks.models import Task, TaskStudent
from apps.tasks.serializers import BasicTaskSerializer, TaskStudentSerializer, TaskSerializer, TaskUserSerializer
from apps.klass.models import Class


class ClassTaskListCreate(generics.ListCreateAPIView):
    permission_classes = (IsAuthenticated, ClassOwnerOrCoTeacherPermission)
    serializer_class = TaskSerializer
    queryset = Task.objects.all()
    lookup_field = 'id'
    lookup_url_kwarg = 'class_id'

    def get_queryset(self):
        klass = self.get_klass()
        self.check_object_permissions(self.request, klass)
        qs = Task.objects.filter(klass=klass)
        return qs

    def get_klass(self):
        class_id = self.kwargs['class_id']
        klass = get_object_or_404(Class.objects.all(), id=class_id)
        return klass

    def perform_create(self, serializer):
        klass = self.get_klass()
        self.check_object_permissions(self.request, klass)
        serializer.save(klass=klass, creator=self.request.user)
        students = User.objects.filter(joined_class=klass)
        task = get_object_or_404(Task, id=serializer.data['id'])
        for student in students:
            TaskStudent.create(task=task, student=student)


class TasksRetrieveUpdateDestroy(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = (IsAuthenticated, ClassOwnerOrCoTeacherPermission)
    serializer_class = TaskSerializer
    queryset = Task.objects.all()
    lookup_field = id
    lookup_url_kwarg = 'note_id'

    def get_object(self):
        task = self.get_task()
        klass = task.klass
        self.check_object_permissions(self.request, klass)
        return task

    def get_task(self):
        task_id = self.kwargs['task_id']
        task = get_object_or_404(Task.objects.all(), id=task_id)
        return task


class ChildTaskList(generics.ListAPIView):
    permission_classes = (IsAuthenticated, ParentChildPermission)
    serializer_class = BasicTaskSerializer
    queryset = Task.objects.all()
    lookup_field = id
    lookup_url_kwarg = 'student_id'

    def get_queryset(self):
        student = self.get_student()
        self.check_object_permissions(self.request, student)
        qs = Task.objects.filter(students=student).distinct()
        return qs

    def get_student(self):
        student_id = self.kwargs['student_id']
        student = get_object_or_404(User.objects.all(), id=student_id)
        return student


class SubmitTaskResult(generics.UpdateAPIView):
    permission_classes = (IsAuthenticated, ClassOwnerOrCoTeacherPermission)
    lookup_field = id
    lookup_url_kwarg = 'task_id'

    def update(self, request, *args, **kwargs):
        students_not_done_task_list = request.data['students_not_done_task_list']
        task_id = self.kwargs['task_id']
        students_in_task = get_object_or_404(Task, id=task_id).students.all()
        for student in students_in_task:
            student_task = get_object_or_404(
                TaskStudent,
                student=student,
                task_id=task_id,
            )
            if student.id in students_not_done_task_list:
                student_task.student_task_status = False
                student_task.save()
            else:
                # print(students_not_done_task_list[0], type(students_not_done_task_list[0s]))
                student_task.student_task_status = True
                student_task.save()
        data = TaskUserSerializer(students_in_task, many=True, context={'task_id': task_id}).data
        return Response(data=data, status=200)


class TaskStudentUpdate(generics.UpdateAPIView):
    permission_classes = (IsAuthenticated, ClassOwnerOrCoTeacherPermission)
    serializer_class = TaskStudentSerializer
    queryset = TaskStudent.objects.all()
    lookup_field = id
    lookup_url_kwarg_student = 'student_id'
    lookup_url_kwarg_task = 'task_id'

    def get_object(self):
        task = self.get_task()
        self.check_object_permissions(self.request, task.klass)
        student = self.get_student()
        task_student = TaskStudent.objects.get(task=task, student=student)
        return task_student

    def get_student(self):
        student_id = self.kwargs['student_id']
        student = get_object_or_404(User.objects.all(), id=student_id)
        return student

    def get_task(self):
        task_id = self.kwargs['task_id']
        task = get_object_or_404(Task.objects.all(), id=task_id)
        return task
