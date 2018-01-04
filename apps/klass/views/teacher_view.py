from rest_framework import generics, status
from rest_framework.generics import get_object_or_404, GenericAPIView
from rest_framework.response import Response

from utils import exc
from ..serializers import TeacherClassSerializer, TeacherClassDetailSerializer, ClassStudentSerializer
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

    # def get(self, request, *args, **kwargs):
    #     klass = self.get_object()
    #     res = klass.get_students_info()
    #     return Response(res, status=status.HTTP_200_OK)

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


class ClassStudentMembership(GenericAPIView):
    """
    Accept student or Decline them
    """
    permission_classes = (TeacherPermission, ClassOwnerPermission)
    queryset = Class.objects.all()
    serializer_class = ClassStudentSerializer
    lookup_field = 'id'
    lookup_url_kwarg = 'class_id'

    def get_student(self):
        student = get_object_or_404(
            self.get_object().pending_students.all(),
            id=self.kwargs['student_id'],
        )
        return student

    def post(self, request, *args, **kwargs):
        klass = self.get_object()
        student = self.get_student()

        klass.accept_student(student)
        return Response(status=status.HTTP_204_NO_CONTENT)

    def delete(self, request, *args, **kwargs):
        klass = self.get_object()
        student = self.get_student()

        klass.decline_student(student)
        return Response(status=status.HTTP_204_NO_CONTENT)
