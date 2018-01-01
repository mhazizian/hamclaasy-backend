from rest_framework import generics

from utils import exc
from ..serializers import TeacherClassSerializer, TeacherClassDetailSerializer
from apps.user.permissions import TeacherPermission, ClassOwnerPermission
from ..models import Class


class TeacherClassList(generics.ListCreateAPIView):
    """
    List all of user's classes, or create a new class.
    """
    permission_classes = (TeacherPermission,)
    serializer_class = TeacherClassSerializer

    def get_queryset(self):
        user = self.request.user
        return user.owned_classes.all()

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)


class TeacherClassDetail(generics.RetrieveUpdateDestroyAPIView):
    """
    Retrieve, update or delete a class instance.
    """
    permission_classes = (TeacherPermission, ClassOwnerPermission)
    serializer_class = TeacherClassDetailSerializer
    queryset = Class.objects.all()
    lookup_field = 'id'
    lookup_url_kwarg = 'class_id'

    def perform_update(self, serializer):
        """
        update class basic info only when there is no student inside it.
        """
        klass = self.get_object()
        if klass.students.count() != 0:
            raise exc.UpdateClassInfoDeniedPermission

        serializer.save()

    def perform_destroy(self, instance):
        instance.delete()
