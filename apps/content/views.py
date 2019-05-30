from rest_framework import generics, permissions, status, exceptions
from rest_framework.generics import get_object_or_404
from rest_framework.response import Response

from apps.content.models import Content
from apps.content.serializers import ContentSerializer, ContentDetailSerializer, ShareContentSerializer
from apps.klass.models import Class
from apps.user.permissions import ClassOwnerPermission
from utils import exc
from django.db.models import Q


class ContentList(generics.ListAPIView):
    """
    List all of contents.
    """
    permission_classes = (permissions.IsAuthenticated,)
    serializer_class = ContentSerializer

    def get_queryset(self):
        return Content.get_users_contents(self.request.user)


class ContentDetail(generics.RetrieveAPIView):
    """
    Retrieve specific content
    """
    permission_classes = (permissions.IsAuthenticated,)
    serializer_class = ContentDetailSerializer
    lookup_field = 'id'
    lookup_url_kwarg = 'content_id'

    def get_queryset(self):
        return Content.get_users_contents(self.request.user)

    def get_object(self):
        obj = super(ContentDetail, self).get_object()
        obj.add_seen_user(self.request.user)
        return obj


class SeenContent(generics.GenericAPIView):
    """
    See specific content
    """
    permission_classes = (permissions.IsAuthenticated,)
    lookup_field = 'id'
    lookup_url_kwarg = 'content_id'

    def get_queryset(self):
        return Content.get_users_contents(self.request.user)

    def post(self, request, *args, **kwargs):
        content = self.get_object()
        content.add_seen_user(self.request.user)
        return Response(status=status.HTTP_204_NO_CONTENT)


class SeenAllContent(generics.GenericAPIView):
    """
    See All Contents
    """
    permission_classes = (permissions.IsAuthenticated,)

    def get(self, request, *args, **kwargs):
        contents = Content.get_users_contents(self.request.user)
        for content in contents:
            self.check_object_permissions(request, content)
            content.add_seen_user(self.request.user)

        return Response(status=status.HTTP_204_NO_CONTENT)



class ShareContent(generics.GenericAPIView):
    """
    Convert specific content
    """
    permission_classes = (permissions.IsAuthenticated,)
    serializer_class = ShareContentSerializer
    lookup_field = 'id'
    lookup_url_kwarg = 'content_id'

    def get_queryset(self):
        return Content.get_users_contents(self.request.user)

    def get_klass(self, klass_id):
        klass = get_object_or_404(
            Class.objects.all(),
            id=klass_id,
        )
        # TODO: What is the co-teachers authority in this situation
        if not ClassOwnerPermission.has_perm(self.request.user, klass):
            raise exceptions.PermissionDenied()

        return klass

    def post(self, request, *args, **kwargs):

        serializer = self.get_serializer_class()(data=request.data)
        serializer.is_valid(raise_exception=True)
        content = self.get_object()

        klass_ids = serializer.validated_data['class_ids']
        for klass_id in klass_ids:
            try:
                content.share_to_post(self.request.user, self.get_klass(int(klass_id)))
            except ValueError:
                raise exc.ParametersIsNotValidException

        return Response(status=status.HTTP_204_NO_CONTENT)
