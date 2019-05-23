from django.core.exceptions import ObjectDoesNotExist
from django.http import Http404
from rest_framework import generics, status
from rest_framework.generics import get_object_or_404, GenericAPIView
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.user.merge_utility import merge_students
from apps.user.serializers import ChildSerializer, BaseUserSerializer
from utils import exc
from utils.common import replace_persian_digit
from utils.oath_android_validator import OauthAppSerializer, validate_oath_for_android
from utils.recaptcha import validate_google_recapcha, GoogleRecaptchaSerializer
from ..serializers import JoinClassSerializer, ParentClassSerializer, ClassInviteCodeSerializer, \
    ParentJoinClassSerializer, ParentJoinClassByIdSerializer
from apps.user.permissions import ParentPermission, ClassParentPermission
from ..models import Class, ClassJoinMethod, ClassStudentMembership


class ParentClassList(generics.ListAPIView):
    """
    List all of given child's classes
    """
    permission_classes = (ParentPermission,)
    serializer_class = ParentClassSerializer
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
    serializer_class = ParentClassSerializer
    queryset = Class.objects.all()
    lookup_field = 'id'
    lookup_url_kwarg = 'class_id'


class ParentChildesInClassInfo(generics.ListAPIView):
    """
    Retrieve a class instance for parents
    """
    permission_classes = (ParentPermission,)
    serializer_class = BaseUserSerializer
    lookup_url_kwarg = 'class_id'

    def get_queryset(self):
        user = self.request.user
        klass_id = self.kwargs[self.lookup_url_kwarg]
        klass = get_object_or_404(Class.objects.all(), id=klass_id)
        return user.childes.all() & klass.students.all()


# class InviteCodeInfo(generics.RetrieveAPIView):
#     """
#     Retrieve information about given invite_code
#     """
#     permission_classes = (AllowAny,)
#     serializer_class = ClassInviteCodeSerializer
#     queryset = ClassStudentMembership.objects.all()
#     lookup_field = 'invite_code'
#     lookup_url_kwarg = 'invite_code'
#
#     def get_object(self):
#         self.kwargs[self.lookup_url_kwarg] = self.kwargs[self.lookup_url_kwarg].upper()
#         try:
#             obj = super(InviteCodeInfo, self).get_object()
#         except Http404:
#             raise exc.InvalidInviteCodeException
#
#         if obj.mother and obj.father:
#             raise exc.InviteCodeExpiredException
#
#         return obj


class InviteCodeInfoBaseView(GenericAPIView):
    permission_classes = (AllowAny,)

    def get_invite_code_info(self, invite_code):
        # TODO : remove applying 'replace_persian_digit' function to given invite_code
        invite_code = replace_persian_digit(invite_code)

        try:
            obj = ClassStudentMembership.objects.get(invite_code=invite_code.upper())
        except ClassStudentMembership.DoesNotExist:
            raise exc.InvalidInviteCodeException

        if obj.mother and obj.father:
            raise exc.InviteCodeExpiredException

        if obj.klass.is_test_class:
            raise exc.JoinClassTestException

        return Response(
            data=ClassInviteCodeSerializer(instance=obj).data,
            status=status.HTTP_200_OK
        )


class InviteCodeInfoWithRecaptcha(InviteCodeInfoBaseView):
    """
    API endpoint for get invite_code information , validate request using google Recaptcha
    """
    permission_classes = (AllowAny,)
    serializer_class = GoogleRecaptchaSerializer

    def post(self, request, invite_code, format=None):
        serializer = self.get_serializer_class()(data=request.data)
        serializer.is_valid(raise_exception=True)

        recaptcha_response = serializer.validated_data['recaptcha_response']
        validate_google_recapcha(recaptcha_response=recaptcha_response)

        res = self.get_invite_code_info(invite_code)
        return res


class InviteCodeInfoWithOAuth(InviteCodeInfoBaseView):
    """
    API endpoint for get invite_code information , validate request using OAuth applications
    """
    permission_classes = (AllowAny,)
    serializer_class = OauthAppSerializer

    def post(self, request, invite_code, format=None):
        serializer = self.get_serializer_class()(data=request.data)
        serializer.is_valid(raise_exception=True)

        validate_oath_for_android(
            client_id=serializer.validated_data['client_id'],
            client_secret=serializer.validated_data['client_secret']
        )

        res = self.get_invite_code_info(invite_code)
        return res


class ParentJoinClassByChildInfo(GenericAPIView):
    """
    API endpoint for parents to join klass and create new childes
    """
    permission_classes = (ParentPermission,)
    serializer_class = ChildSerializer

    def post(self, request, *args, **kwargs):
        serializer = ParentJoinClassSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        invite_code = replace_persian_digit(serializer.validated_data['invite_code'])

        membership = ClassStudentMembership.get_by_invite_code(
            invite_code=invite_code.upper())

        if membership.klass.is_test_class:
            raise exc.JoinClassTestException

        membership.student.add_parent(
            parent=request.user,
            first_name=serializer.validated_data['first_name'],
            last_name=serializer.validated_data['last_name'],
            gender=serializer.validated_data['gender'],
            image_uuid=serializer.validated_data['image_uuid'],
        )
        membership.update_join_date()

        return Response(
            data=self.get_serializer(instance=membership.student).data,
            status=status.HTTP_200_OK
        )


class ParentJoinClassByChildId(APIView):
    """
    API endpoint for parents to join klass by using an existing child
    """
    permission_classes = (ParentPermission,)
    serializer_class = ParentJoinClassByIdSerializer

    def post(self, request, *args, **kwargs):
        serializer = self.serializer_class(data=request.data)
        serializer.is_valid(raise_exception=True)

        invite_code = replace_persian_digit(serializer.validated_data['invite_code'])

        membership = ClassStudentMembership.get_by_invite_code(
            invite_code=invite_code.upper())

        if membership.klass.is_test_class:
            raise exc.JoinClassTestException

        try:
            child = request.user.childes.get(id=serializer.validated_data['child_id'])
        except ObjectDoesNotExist:
            raise exc.ChildNotFoundException

        merge_students(
            main_student=child,
            minor_student=membership.student
        )
        membership.update_join_date()

        return Response(
            data=BaseUserSerializer(instance=child).data,
            status=status.HTTP_200_OK
        )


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
