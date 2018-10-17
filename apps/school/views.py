from rest_framework import status
from rest_framework.generics import GenericAPIView
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.school.serializers import SchoolInfoSerializer, JoinSchoolSerializer
from apps.user.permissions import TeacherPermission
from .models import JoinRequestSchool, School
from utils import exc
from utils.common import replace_persian_digit
from utils.oath_android_validator import OauthAppSerializer, validate_oath_for_android
from utils.recaptcha import GoogleRecaptchaSerializer, validate_google_recapcha


class SchoolJoinCodeInfoBaseView(GenericAPIView):
    permission_classes = (TeacherPermission,)

    def get_join_code_info(self, join_code):
        # TODO : remove applying 'replace_persian_digit' function to given invite_code
        join_code = replace_persian_digit(join_code)

        try:
            obj = School.objects.get(join_code=join_code.upper())
        except School.DoesNotExist:
            raise exc.InvalidInviteCodeException

        return Response(
            data=SchoolInfoSerializer(instance=obj).data,
            status=status.HTTP_200_OK
        )


class SchoolJoinCodeInfoWithRecaptcha(SchoolJoinCodeInfoBaseView):
    """
    API endpoint for get join_code information , validate request using google Recaptcha
    """
    permission_classes = (TeacherPermission,)
    serializer_class = GoogleRecaptchaSerializer

    def post(self, request, join_code, format=None):
        serializer = self.get_serializer_class()(data=request.data)
        serializer.is_valid(raise_exception=True)

        recaptcha_response = serializer.validated_data['recaptcha_response']
        validate_google_recapcha(recaptcha_response=recaptcha_response)

        res = self.get_join_code_info(join_code)
        return res


class SchoolJoinCodeInfoWithOAuth(SchoolJoinCodeInfoBaseView):
    """
    API endpoint for get join_code information , validate request using OAuth applications
    """
    permission_classes = (TeacherPermission,)
    serializer_class = OauthAppSerializer

    def post(self, request, join_code, format=None):
        serializer = self.get_serializer_class()(data=request.data)
        serializer.is_valid(raise_exception=True)

        validate_oath_for_android(
            client_id=serializer.validated_data['client_id'],
            client_secret=serializer.validated_data['client_secret']
        )

        res = self.get_join_code_info(join_code)
        return res


class TeacherJoinSchoolByJoinCode(APIView):
    """
    API endpoint for teachers to request joining school
    """
    permission_classes = (TeacherPermission,)
    serializer_class = JoinSchoolSerializer

    def post(self, request, *args, **kwargs):
        serializer = self.serializer_class(data=request.data)
        serializer.is_valid(raise_exception=True)

        # TODO : complete this part.

        # invite_code = replace_persian_digit(serializer.validated_data['invite_code'])
        # JoinRequestSchool.objects.create(klass=, school=, applicant_id=request.user)

        return Response(
            # data=BaseUserSerializer(instance=membership.student).data,
            data={},
            status=status.HTTP_200_OK
        )