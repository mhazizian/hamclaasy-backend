from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView

from ..serializers import StudentClassSerializer, JoinClassSerializer
from apps.user.permissions import StudentPermission, ClassStudentPermission
from ..models import Class, ClassJoinMethod


class StudentClassList(generics.ListAPIView):
    """
    List all of user's classes, or create a new class.
    """
    permission_classes = (StudentPermission,)
    serializer_class = StudentClassSerializer

    def get_queryset(self):
        user = self.request.user
        return user.joined_classes.all().order_by('last_name')


class StudentClassDetail(generics.RetrieveAPIView):
    """
    Retrieve a class instance.
    """
    permission_classes = (StudentPermission, ClassStudentPermission)
    serializer_class = StudentClassSerializer
    queryset = Class.objects.all().order_by('-id')
    lookup_field = 'id'
    lookup_url_kwarg = 'class_id'


class StudentJoinClass(APIView):
    permission_classes = [StudentPermission, ]
    serializer_class = JoinClassSerializer

    def post(self, request):
        serializer = JoinClassSerializer(data=request.data)
        if serializer.is_valid():
            klass = Class.add_student_request(
                invite_code=serializer['invite_code'].value,
                student=request.user,
                class_join_method=ClassJoinMethod.BY_STUDENT.value
            )
            return Response(
                StudentClassSerializer(instance=klass).data,
                status=status.HTTP_200_OK
            )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
