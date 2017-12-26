from rest_framework import generics, exceptions
from rest_framework.generics import get_object_or_404

from apps.group.serializers import GroupAdminSerializer
from apps.klass.models import Class
from apps.user.permissions import GroupAdminPermission, TeacherPermission, ClassOwnerPermission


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
