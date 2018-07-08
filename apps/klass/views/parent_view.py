from rest_framework import generics, status
from rest_framework.generics import get_object_or_404, GenericAPIView
from rest_framework.response import Response

from ..serializers import StudentClassSerializer, JoinClassSerializer, \
    ParentClassSerializer, ClassInviteCodeSerializer
from apps.user.permissions import ParentPermission, ClassParentPermission
from ..models import Class, ClassJoinMethod, ClassStudentMembership


class ParentClassList(generics.ListAPIView):
    """
    List all of given child's classes
    """
    permission_classes = (ParentPermission,)
    serializer_class = StudentClassSerializer
    lookup_url_kwarg = 'child_id'

    def get_queryset(self):
        user = self.request.user
        child_id = self.kwargs[self.lookup_url_kwarg]
        child = get_object_or_404(user.childes, pk=child_id)

        return child.joined_classes.all().order_by('-create_date')


class ParentClassDetail(generics.RetrieveAPIView):
    """
    Retrieve a class instance for parents
    """
    permission_classes = (ParentPermission, ClassParentPermission)
    serializer_class = StudentClassSerializer
    queryset = Class.objects.all()
    lookup_field = 'id'
    lookup_url_kwarg = 'class_id'


class InviteCodeInfo(generics.RetrieveAPIView):
    """
    Retrieve information about given invite_code
    """
    permission_classes = (ParentPermission,)
    serializer_class = ClassInviteCodeSerializer
    queryset = ClassStudentMembership.objects.all()
    lookup_field = 'invite_code'
    lookup_url_kwarg = 'invite_code'

    def get_object(self):
        self.kwargs[self.lookup_url_kwarg] = self.kwargs[self.lookup_url_kwarg].upper()
        return super(InviteCodeInfo, self).get_object()


# Views used for old API:

class ParentJoinClassRequest(GenericAPIView):
    """
    submit JoinClassRequest for given child.
    """
    permission_classes = (ParentPermission,)
    serializer_class = JoinClassSerializer
    lookup_field = 'id'
    lookup_url_kwarg = 'child_id'

    def get_queryset(self):
        user = self.request.user
        return user.childes.all()

    def post(self, request, *args, **kwargs):
        serializer = JoinClassSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        klass = Class.add_student_request(
            invite_code=serializer['invite_code'].value,
            student=self.get_object(),
            class_join_method=ClassJoinMethod.BY_PARENT.value,
            raise_exception=True,
        )

        return Response(
            ParentClassSerializer(instance=klass).data,
            status=status.HTTP_200_OK
        )
