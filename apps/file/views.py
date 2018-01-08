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
from utils.common import save_files_to_media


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

        file_objs = save_files_to_media(
            request.FILES, request.user, klass=klass)
        response = upload_files(file_objs, klass=klass)
        return Response(data=response, status=status.HTTP_200_OK)


class UploadPublicFileView(APIView):
    permission_classes = (IsAdminUser,)

    def post(self, request, format=None):
        if not request.FILES:
            raise exc.NullFilesRequestException

        file_objs = save_files_to_media(
            request.FILES, request.user, is_public=True)
        response = upload_files(file_objs, is_public=True)
        return Response(data=response, status=status.HTTP_200_OK)


class UserAvatarsMaleView(APIView):
    permission_classes = (AllowAny,)

    def get(self, request, format=None):
        return Response(data=public_files.user_avatars_male, status=status.HTTP_200_OK)


class UserAvatarsFeMaleView(APIView):
    permission_classes = (AllowAny,)

    def get(self, request, format=None):
        return Response(data=public_files.user_avatars_female, status=status.HTTP_200_OK)


class ClassImagesMaleView(APIView):
    permission_classes = (AllowAny,)

    def get(self, request, format=None):
        return Response(data=public_files.class_images_male, status=status.HTTP_200_OK)


class ClassImagesFemaleView(APIView):
    permission_classes = (AllowAny,)

    def get(self, request, format=None):
        return Response(data=public_files.class_images_female, status=status.HTTP_200_OK)


class BadgeImagesView(APIView):
    permission_classes = (AllowAny,)

    def get(self, request, format=None):
        return Response(data=public_files.badge_images, status=status.HTTP_200_OK)
