from rest_framework import generics
from .serializers import ClassSerializer
from apps.user.permissions import TeacherPermission, ClassPermission
from .models import Class


class ClassList(generics.ListCreateAPIView):
    """
    List all of user's classes, or create a new class.
    """
    permission_classes = (TeacherPermission,)
    serializer_class = ClassSerializer

    def get_queryset(self):
        user = self.request.user
        return user.owned_classes.all()

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)


class ClassDetail(generics.RetrieveUpdateDestroyAPIView):
    """
    Retrieve, update or delete a class instance.
    """
    permission_classes = (TeacherPermission, ClassPermission)
    serializer_class = ClassSerializer
    queryset = Class.objects.all()

    def perform_update(self, serializer):
        serializer.save()

    def perform_destroy(self, instance):
        instance.delete()
