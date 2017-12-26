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


class ClassGroupList(generics.ListCreateAPIView):
    """
    List all of user's classes, or create a new class.
    """
    permission_classes = (GroupAdminPermission, TeacherPermission)
    serializer_class = GroupAdminSerializer
    lookup_field = 'id'
    lookup_url_kwarg = 'class_id'

    def get_klass(self):
        klass = get_object_or_404(
            Class.objects.all(),
            id=self.kwargs[self.lookup_url_kwarg],
        )

        if not ClassOwnerPermission.has_perm(self.request.user, klass):
            raise exceptions.PermissionDenied()
        return klass

    def get_queryset(self):
        klass = self.get_klass()
        return klass.groups.all()

    def perform_create(self, serializer):
        klass = self.get_klass()
        serializer.save(klass=klass, creator=self.request.user)
