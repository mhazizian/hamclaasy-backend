from django.contrib.auth import get_user_model
from rest_framework import permissions, status
from rest_framework.generics import GenericAPIView, get_object_or_404
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.user.permissions import TeacherStudentPermission

from ..models import Class, GRADE_CHOICES


class ClassStudentTuple:
    def __init__(self, klass, student):
        self.klass = klass
        self.student = student


class ClassDetailPerStudent(GenericAPIView):
    """
    Remove Student from class,
    return nothing on destroy

    available to class owner(Teacher) and parents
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
        klass.remove_student(obj.student)
        return Response(status=status.HTTP_204_NO_CONTENT)


class ClassGrades(APIView):
    def get(self, request):
        res = [{"key": choice[0], "value": choice[1]} for choice in GRADE_CHOICES]

        return Response(res)
