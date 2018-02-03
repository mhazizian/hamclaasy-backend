from rest_framework import status
from rest_framework.generics import GenericAPIView
from rest_framework.response import Response
from rest_framework.permissions import IsAdminUser, AllowAny
from rest_framework.views import APIView

from . import public_files
from apps.klass.models import Class
from apps.user.permissions import TeacherPermission
from utils import exc
from utils.backtory import upload_files
from utils.common import save_files_to_media, save_files_to_media2


class UploadToClassView(GenericAPIView):
    # TODO: Check Permission
    permission_classes = (TeacherPermission,)
    queryset = Class.objects.all()
    lookup_field = 'id'
    lookup_url_kwarg = 'class_id'

    def post(self, request, class_id, format=None):
        try:
            klass = Class.objects.get(id=class_id)
        except Class.DoesNotExist:
            raise exc.ClassNotFoundException

        if not request.FILES:
            raise exc.NullFilesRequestException

        file_objs = save_files_to_media(request, klass=klass)
        response = upload_files(file_objs, klass=klass)
        return Response(data=response)


class UploadToClassView2(GenericAPIView):
    # TODO: Check Permission
    permission_classes = (TeacherPermission,)
    queryset = Class.objects.all()
    lookup_field = 'id'
    lookup_url_kwarg = 'class_id'

    def post(self, request, class_id, format=None):
        try:
            klass = Class.objects.get(id=class_id)
        except Class.DoesNotExist:
            raise exc.ClassNotFoundException

        if not request.FILES:
            raise exc.NullFilesRequestException

        file_objs = save_files_to_media2(request, klass=klass)
        response = upload_files(file_objs, klass=klass)
        return Response(data=response)


class UploadPublicFileView(APIView):
    permission_classes = (IsAdminUser,)

    def post(self, request, format=None):
        if not request.FILES:
            raise exc.NullFilesRequestException

        file_objs = save_files_to_media(request, is_public=True)
        response = upload_files(file_objs, is_public=True)
        return Response(data=response)


class UserAvatarsMaleView(APIView):
    # TODO: Remove This Class
    permission_classes = (AllowAny,)

    def get(self, request, format=None):
        return Response(data=public_files.student_avatars_male)


class UserAvatarsFeMaleView(APIView):
    # TODO: Remove This Class
    permission_classes = (AllowAny,)

    def get(self, request, format=None):
        return Response(data=public_files.student_avatars_female)


class ClassImagesMaleView(APIView):
    # TODO: Remove This Class
    permission_classes = (AllowAny,)

    def get(self, request, format=None):
        return Response(data=public_files.class_images_male)


class ClassImagesFemaleView(APIView):
    # TODO: Remove This Class
    permission_classes = (AllowAny,)

    def get(self, request, format=None):
        return Response(data=public_files.class_images_female)


class BadgeImagesView(APIView):
    # TODO: Remove This Class
    permission_classes = (AllowAny,)

    def get(self, request, format=None):
        return Response(data=public_files.badge_images)


class PublicIconsView(APIView):
    permission_classes = (AllowAny,)

    def get(self, request, format=None):
        cat = request.GET.get('cat')
        cat_icons = {
            'student_male': public_files.student_avatars_male,
            'student_female': public_files.student_avatars_female,
            'teacher_or_parents_male': public_files.teacher_or_parents_avatars_male,
            'teacher_or_parents_female': public_files.teacher_or_parents_avatars_female,
            'class_images_male': public_files.class_images_male,
            'class_images_female': public_files.class_images_female,
            'badge_images': public_files.badge_images,
        }
        if cat not in cat_icons.keys():
            raise exc.ParametersIsNotValidException

        return Response(data=cat_icons[cat])
