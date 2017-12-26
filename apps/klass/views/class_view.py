from django.contrib.auth import get_user_model
from rest_framework import permissions, status, generics, exceptions
from rest_framework.generics import GenericAPIView, get_object_or_404
from rest_framework.response import Response

from apps.group.models import Group
from apps.group.serializers import GroupAdminSerializer
from apps.user.permissions import TeacherStudentPermission, GroupAdminPermission, TeacherPermission, \
    ClassOwnerPermission

from ..models import Class


class ClassStudentTuple:
    def __init__(self, klass, student):
        self.klass = klass
        self.student = student


class ClassDetailPerStudent(GenericAPIView):
    """
    Remove Student from class,
    return nothing on destroy
    """
    permission_classes = (permissions.IsAuthenticated, TeacherStudentPermission)

    def get_object(self):
        klass = get_object_or_404(
            Class.objects.all(),
            pk=self.kwargs['class_id'],
        )
        student = get_object_or_404(
            get_user_model().objects.all(),
            pk=self.kwargs['student_id'],
        )
        obj = ClassStudentTuple(klass, student)

        self.check_object_permissions(self.request, obj)
        return obj

    def delete(self, request, *args, **kwargs):
        obj = self.get_object()

        klass = obj.klass
        klass.student_remove(obj.student)
        return Response(status=status.HTTP_204_NO_CONTENT)
