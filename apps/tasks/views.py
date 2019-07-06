from rest_framework import generics
from rest_framework.generics import get_object_or_404
from rest_framework.permissions import IsAuthenticated

from apps.user.permissions import TeacherPermission, ClassOwnerOrCoTeacherPermission, ParentChildPermission
from apps.user.models import User
from apps.tasks.models import Task, TaskStudent
from apps.tasks.serializers import  BasicTaskSerializer
from apps.klass.models import Class


class ClassTaskListCreate(generics.ListCreateAPIView):
    permission_classes = (IsAuthenticated, ClassOwnerOrCoTeacherPermission)
    serializer_class = BasicTaskSerializer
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
        task_id = serializer.data['id']
        for student in students:
            TaskStudent.objects.create(task_id=task_id, student=student)


class TasksRetrieveUpdateDestroy(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = (IsAuthenticated, ClassOwnerOrCoTeacherPermission)
    serializer_class = BasicTaskSerializer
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
