from rest_framework import status, generics
from rest_framework.generics import GenericAPIView, get_object_or_404
from rest_framework.response import Response

from apps.klass.models import Class
from apps.klass.serializers import TeacherClassSerializer, ManagerClassDetailSerializer
from apps.school.permissions import ManagerPermission, ManagerJoinRequestObjectPermission, ManagerClassPermission, \
    ManagerSchoolPermission, TeacherJoinRequestObjectPermission
from apps.school.serializers import SchoolInfoSerializer, SchoolSerializer, JoinRequestSchoolSerializer, \
    JoinRequestManagerSideSerializer, JoinRequestAcceptanceSerializer, ClassIDSerializer
from apps.user.models import User
from apps.user.permissions import TeacherPermission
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

    def join_request_create(self, request, serializer, school):
        klass = Class.objects.filter(id=serializer.validated_data['klass_id'])
        if klass.exists():
            if klass.first().school:
                raise exc.ClassAlreadyJoinedToSchoolException
            else:
                join_req = JoinRequestSchool.objects.filter(
                    klass_id=serializer.validated_data['klass_id'],
                    school_id=school.id,
                )

                if not join_req.exists():
                    JoinRequestSchool.objects.create(
                        klass=Class.objects.get(id=serializer.validated_data['klass_id']),
                        school_id=school.id,
                        applicant_id=request.user
                    )
                else:
                    raise exc.TeacherAlreadyRequestedJoinSchoolException
        else:
            raise exc.ClassNotFoundException

        return Response(
            data={
                'klass_id': serializer.validated_data['klass_id'],
                'school': SchoolInfoSerializer(school).data,
                'applicant_id': request.user.id
            },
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
        if self.validate_with_recaptcha(request):
            res = self.get_join_code_info(join_code)
        return res


class SchoolJoinCodeInfoWithOAuth(SchoolJoinCodeInfoBaseView):
    """
    API endpoint for get join_code information , validate request using OAuth applications
    """
    permission_classes = (TeacherPermission,)
    serializer_class = OauthAppSerializer

    def validate_with_oauth(self, request):
        serializer = OauthAppSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        return validate_oath_for_android(
            client_id=serializer.validated_data['client_id'],
            client_secret=serializer.validated_data['client_secret']
        )

    def post(self, request, join_code, format=None):
        if self.validate_with_oauth(request):
            res = self.get_join_code_info(join_code)
        return res


class ClassJoinSchoolByJoinCodeWithRecaptcha(SchoolJoinCodeInfoWithRecaptcha):
    """
    API endpoint for teachers to request joining school
    """
    permission_classes = (TeacherPermission,)
    serializer_class = JoinRequestSchoolSerializer

    def post(self, request, join_code, *args, **kwargs):
        school = self.get_school(join_code)
        serializer = self.serializer_class(data=request.data)
        serializer.is_valid(raise_exception=True)

        if self.validate_with_recaptcha(request):
            return self.join_request_create(request, serializer, school)

        raise exc.UserIsNotTeacherException


class ClassJoinSchoolByJoinCodeWithOAuth(SchoolJoinCodeInfoWithOAuth):
    """
    API endpoint for teachers to request joining school
    """
    permission_classes = (TeacherPermission,)
    serializer_class = JoinRequestSchoolSerializer

    def post(self, request, *args, join_code, **kwargs):
        school = self.get_school(join_code)
        serializer = self.serializer_class(data=request.data)
        serializer.is_valid(raise_exception=True)

        if self.validate_with_oauth(request):
            return self.join_request_create(request, serializer, school)

        raise exc.UserIsNotTeacherException


class ClassJoinSchoolCancel(generics.DestroyAPIView):
    permission_classes = (TeacherPermission, TeacherJoinRequestObjectPermission)
    queryset = JoinRequestSchool.objects.all()
    lookup_field = 'klass_id'
    lookup_url_kwarg = 'class_id'


class SchoolListCreate(generics.ListCreateAPIView):
    permission_classes = (ManagerPermission,)
    serializer_class = SchoolSerializer

    def get_queryset(self):
        user = self.request.user
        return School.objects.filter(manager=user)

    def perform_create(self, serializer):
        serializer.save(manager=self.request.user)


class SchoolUpdateDestroy(generics.UpdateAPIView, generics.DestroyAPIView):
    permission_classes = (ManagerSchoolPermission,)
    serializer_class = SchoolSerializer
    queryset = School.objects.all()
    lookup_field = 'id'
    lookup_url_kwarg = 'school_id'


class SchoolRetrieve(generics.RetrieveAPIView):
    permission_classes = (ManagerSchoolPermission,)
    queryset = School.objects.all()
    lookup_field = 'id'
    lookup_url_kwarg = 'school_id'

    def retrieve(self, request, *args, **kwargs):
        school = self.get_object()
        klasses = Class.objects.all().filter(school_id=school.id)
        join_requests = JoinRequestSchool.objects.filter(school_id=school.id)
        # serializer = self.get_serializer({'school': school, 'klasses': klasses, 'join_requests': join_requests})
        # serializer.save(klasses=klasses, join_requests=join_requests)
        return Response(
            {
                "school": SchoolSerializer(school).data,
                "klasses": TeacherClassSerializer(klasses, many=True).data,
                "join_requests": JoinRequestManagerSideSerializer(join_requests, many=True).data
            }
        )


class JoinRequestList(generics.ListAPIView):
    permission_classes = (ManagerPermission, ManagerSchoolPermission)
    serializer_class = JoinRequestManagerSideSerializer
    lookup_field = 'school'
    lookup_url_kwarg = 'school_id'

    def get_queryset(self):
        school = self.get_school()
        join_reqs = JoinRequestSchool.objects.filter(school_id=school.id)
        return join_reqs

    def get_school(self):
        school = get_object_or_404(
            School.objects.all(),
            id=self.kwargs['school_id'],
        )
        self.check_object_permissions(self.request, school)
        return school


class JoinRequestDeclineAccept(GenericAPIView):
    permission_classes = (ManagerPermission, ManagerJoinRequestObjectPermission)
    serializer_class = JoinRequestAcceptanceSerializer
    queryset = JoinRequestSchool.objects.all()
    lookup_field = 'id'
    lookup_url_kwarg = 'join_request_id'

    def post(self, request, *args, **kwargs):
        serializer = self.serializer_class(data=request.data)
        serializer.is_valid(raise_exception=True)

        join_req = self.get_object()
        if serializer.data['join_request_acceptance']:
            klass = join_req.klass
            klass.school = join_req.school
            klass.save()
            join_req.delete()
            response = Response(
                data=TeacherClassSerializer(instance=klass).data,
                status=status.HTTP_200_OK
            )

        else:
            join_req.delete()
            response = Response(status=status.HTTP_204_NO_CONTENT)

        return response


class SchoolClasses(generics.ListAPIView, generics.DestroyAPIView):
    permission_classes = (ManagerPermission, ManagerClassPermission)
    lookup_field = 'school'
    lookup_url_kwarg = 'school_id'

    def get_queryset(self):
        school = self.get_specific_school()
        return Class.objects.filter(school_id=school.id)

    def get_specific_school(self):
        school = get_object_or_404(
            School.objects.all(),
            id=self.kwargs['school_id'],
            manager=self.request.user,
        )
        return school

    def get_serializer_class(self):
        if self.request.method == 'DELETE':
            return ClassIDSerializer
        if self.request.method == 'GET':
            return TeacherClassSerializer

    def destroy(self, request, *args, **kwargs):
        serializer = self.get_serializer_class()(data=request.data)
        serializer.is_valid(raise_exception=True)
        klass = get_object_or_404(
            queryset=Class.objects.all(),
            id=serializer.data['klass_id'],
        )
        self.check_object_permissions(request, obj=klass)
        klass.school = None
        klass.save()
        return Response(status=status.HTTP_204_NO_CONTENT)


class ManagerSchoolClassDetail(generics.RetrieveAPIView):
    permission_classes = (ManagerPermission, ManagerClassPermission)
    serializer_class = ManagerClassDetailSerializer
    queryset = Class.objects.all()
    lookup_field = 'id'
    lookup_url_kwarg = 'class_id'
