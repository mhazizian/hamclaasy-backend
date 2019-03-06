from rest_framework import status, generics
from rest_framework.generics import GenericAPIView
from rest_framework.response import Response

from apps.school.permissions import ManagerPermission
from apps.school.serializers import SchoolInfoSerializer, JoinSchoolSerializer, SchoolSerializer
from apps.user.permissions import TeacherPermission
from utils.exc import UserIsNotTeacherException
from .models import JoinRequestSchool, School
from utils import exc
from utils.common import replace_persian_digit
from utils.oath_android_validator import OauthAppSerializer, validate_oath_for_android
from utils.recaptcha import GoogleRecaptchaSerializer, validate_google_recapcha


class SchoolJoinCodeInfoBaseView(GenericAPIView):
    permission_classes = (TeacherPermission,)

    def get_school(self, join_code):
        try:
            obj = School.objects.get(join_code=join_code.upper())
        except School.DoesNotExist:
            raise exc.InvalidInviteCodeException

        return obj

    def get_join_code_info(self, join_code):
        # TODO : remove applying 'replace_persian_digit' function to given invite_code
        join_code = replace_persian_digit(join_code)
        school = self.get_school(join_code)
        info = SchoolInfoSerializer(instance=school)
        return Response(
            data=info.data,
            status=status.HTTP_200_OK
        )


class SchoolJoinCodeInfoWithRecaptcha(SchoolJoinCodeInfoBaseView):
    """
    API endpoint for get join_code information , validate request using google Recaptcha
    """
    permission_classes = (TeacherPermission,)
    serializer_class = GoogleRecaptchaSerializer

    def validate_with_recaptcha(self, request):
        serializer = self.get_serializer_class()(data=request.data)
        serializer.is_valid(raise_exception=True)

        recaptcha_response = serializer.validated_data['recaptcha_response']
        return validate_google_recapcha(recaptcha_response=recaptcha_response)

    def post(self, request, join_code, format=None):
        if self.check_permissions(request):
            if self.validate_with_recaptcha(request):
                res = self.get_join_code_info(join_code)
            return res
        raise UserIsNotTeacherException


class SchoolJoinCodeInfoWithOAuth(SchoolJoinCodeInfoBaseView):
    """
    API endpoint for get join_code information , validate request using OAuth applications
    """
    permission_classes = (TeacherPermission,)
    serializer_class = OauthAppSerializer

    def validate_with_oauth(self, request):
        serializer = self.get_serializer_class()(data=request.data)
        serializer.is_valid(raise_exception=True)

        return validate_oath_for_android(
            client_id=serializer.validated_data['client_id'],
            client_secret=serializer.validated_data['client_secret']
        )

    def post(self, request, join_code, format=None):
        if self.check_permissions(request):
            if self.validate_with_oauth(request):
                res = self.get_join_code_info(join_code)
                return res
        raise UserIsNotTeacherException


class ClassJoinSchoolByJoinCodeWithRecaptcha(SchoolJoinCodeInfoWithRecaptcha):
    """
    API endpoint for teachers to request joining school
    """
    permission_classes = (TeacherPermission,)
    serializer_class = JoinSchoolSerializer

    def post(self, request, join_code, *args, **kwargs):
        if self.check_permissions(request):
            serializer = self.serializer_class(data=request.data)
            serializer.is_valid(raise_exception=True)

            if self.validate_with_recaptcha(request):
                JoinRequestSchool.objects.create(
                    klass=serializer.klass_id,
                    school=self.get_school(join_code),
                    applicant_id=request.user
                )

            return Response(
                data={},
                status=status.HTTP_200_OK
            )
        raise UserIsNotTeacherException


class ClassJoinSchoolByJoinCodeWithOAuth(SchoolJoinCodeInfoWithOAuth):
    """
    API endpoint for teachers to request joining school
    """
    permission_classes = (TeacherPermission,)
    serializer_class = JoinSchoolSerializer

    def post(self, request, *args, join_code, **kwargs):
        if self.check_permissions(request):
            serializer = self.serializer_class(data=request.data)
            serializer.is_valid(raise_exception=True)

            if self.validate_with_oauth(request):
                JoinRequestSchool.objects.create(
                    klass=serializer.klass_id,
                    school=self.get_school(join_code),
                    applicant_id=request.user
                )

            return Response(
                # data=BaseUserSerializer(instance=membership.student).data,
                data={},
                status=status.HTTP_200_OK
            )

        raise UserIsNotTeacherException


class SchoolListCreate(generics.ListCreateAPIView):
    permission_classes = (ManagerPermission,)
    serializer_class = SchoolSerializer

    def get_queryset(self):
        user = self.request.user
        return School.objects.filter(manager=user)

    def perform_create(self, serializer):
        serializer.save(manager=self.request.user)
