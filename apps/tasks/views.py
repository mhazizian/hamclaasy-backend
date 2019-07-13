from django.utils import timezone

from django.contrib.auth.decorators import login_required

from rest_framework import generics, exceptions, status
from rest_framework.generics import get_object_or_404
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.user.permissions import TeacherPermission, ClassOwnerOrCoTeacherPermission, ParentChildPermission
from apps.user.models import User
from apps.tasks.models import Task, TaskStudent
from apps.tasks.serializers import BasicTaskSerializer, TaskStudentSerializer, TaskSerializer, TaskUserSerializer
from apps.tasks.task import when_task_expiration
from apps.klass.models import Class

from celery.task.control import revoke
from datetime import datetime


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
        new_expiration = datetime.strptime(self.request.data['expiration_date'], '%Y-%m-%dT%H:%M:%S.%f%z')
        celery_task = when_task_expiration.apply_async((task.id,), eta=new_expiration)
        task.celery_task_id = celery_task.id
        task.save()
        data = TaskSerializer(task).data
        return Response(data=data, status=200)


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

    def perform_update(self, serializer):
        task = self.get_task()
        if not task.task_expired and self.request.data['expiration_date']:
            revoke(task.celery_task_id, terminate=True)
            new_expiration = datetime.strptime(self.request.data['expiration_date'], '%Y-%m-%dT%H:%M:%S.%f%z')
            celery_task = when_task_expiration.apply_async((task.id,), eta=new_expiration)
            # TODO: check if update expiration_date itself or we need do that manually.
            serializer.save(celery_task_id=celery_task.id)
        else:
            serializer.save()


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
        # TODO : i just add this line to remember tomorrow extend this ability.
        task = self.get_task()
        if not task.task_expired:
            revoke(task.celery_task_id, terminate=True)
            task.task_expired = True
            task.save()
        students_not_done_task_list = request.data['students_not_done_task_list']
        students_in_task = task.students.all()
        for student in students_in_task:
            student_task = get_object_or_404(
                TaskStudent,
                student=student,
                task=task,
            )
            if student.id in students_not_done_task_list:
                student_task.student_task_status = False
                student_task.save()
            else:
                student_task.student_task_status = True
                student_task.save()
        data = TaskUserSerializer(students_in_task, many=True, context={'task_id': task.id}).data
        return Response(data=data, status=200)

    def get_task(self):
        task_id = self.kwargs['task_id']
        task = get_object_or_404(Task.objects.all(), id=task_id)
        return task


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
