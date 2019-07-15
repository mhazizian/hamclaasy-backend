from rest_framework import generics
from rest_framework.generics import get_object_or_404
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.user.permissions import ClassOwnerOrCoTeacherPermission, ParentChildPermission
from apps.user.models import User
from apps.tasks.models import Task, TaskStudent
from apps.tasks.serializers import ParentTaskSerializer, TaskStudentSerializer, TaskSerializer, \
    StatisticalTaskSerializer
from apps.tasks.tasks import when_task_expiration, update_students_done_count
from apps.klass.models import Class

from datetime import datetime

from celery.task.control import revoke


class ClassTaskListCreate(generics.ListCreateAPIView):
    permission_classes = (IsAuthenticated, ClassOwnerOrCoTeacherPermission)
    serializer_class = StatisticalTaskSerializer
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
        expiration_date = datetime.strptime(self.request.data['expiration_date'], '%Y-%m-%dT%H:%M:%S.%f%z')
        celery_task = when_task_expiration.apply_async((task.id,), eta=expiration_date)
        task.celery_task_id = celery_task.id
        task.save()


class TasksRetrieveUpdateDestroy(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = (IsAuthenticated, ClassOwnerOrCoTeacherPermission)
    serializer_class = TaskSerializer
    queryset = Task.objects.all()
    lookup_field = 'id'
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
            serializer.save(celery_task_id=celery_task.id)
        else:
            serializer.save()


class ChildTaskList(generics.ListAPIView):
    permission_classes = (IsAuthenticated, ParentChildPermission)
    serializer_class = ParentTaskSerializer
    queryset = Task.objects.all()
    lookup_field = 'id'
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

    def get_serializer_context(self):
        return {'student_id': self.kwargs['student_id']}


class SubmitTaskResult(generics.UpdateAPIView):
    permission_classes = (IsAuthenticated, ClassOwnerOrCoTeacherPermission)
    lookup_field = 'id'
    lookup_url_kwarg = 'task_id'

    def update(self, request, *args, **kwargs):
        task = self.get_task()
        self.check_object_permissions(self.request, task.klass)
        task = self.get_task()
        task.expired()
        students_not_done_task_list = request.data['students_not_done_task_list']
        task.submit_task_result(students_not_done_task=students_not_done_task_list)
        return Response(status=204)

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

    def perform_update(self, serializer):
        serializer.save()
        update_students_done_count.delay(task_id=self.kwargs['task_id']) #
