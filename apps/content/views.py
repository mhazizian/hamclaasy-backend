from rest_framework import generics, permissions, status, exceptions
from rest_framework.generics import get_object_or_404
from rest_framework.response import Response

from apps.content.models import Content
from apps.content.serializers import ContentSerializer, ContentDetailSerializer, ShareContentSerializer
from apps.klass.models import Class
from apps.user.permissions import ClassOwnerPermission
from utils import exc


class ContentList(generics.ListAPIView):
    """
    List all of contents.
    """
    permission_classes = (permissions.IsAuthenticated,)
    serializer_class = ContentSerializer

    def get_queryset(self):
        filter_context = dict(
            audience='A',
        )
        if self.request.user.is_teacher and not self.request.user.is_parent:
            filter_context['audience'] = 'T'
        if not self.request.user.is_teacher and self.request.user.is_parent:
            filter_context['audience'] = 'P'

        return Content.objects.filter(**filter_context).order_by('-create_date')


class ContentDetail(generics.RetrieveAPIView):
    """
    Retrieve specific content
    """
    permission_classes = (permissions.IsAuthenticated,)
    serializer_class = ContentDetailSerializer
    queryset = Content.objects.all()
    lookup_field = 'id'
    lookup_url_kwarg = 'content_id'

    def get_object(self):
        obj = super(ContentDetail, self).get_object()
        obj.add_seen_user(self.request.user)
        return obj


class SeenContent(generics.GenericAPIView):
    """
    See specific content
    """
    permission_classes = (permissions.IsAuthenticated,)
    queryset = Content.objects.all()
    lookup_field = 'id'
    lookup_url_kwarg = 'content_id'

    def post(self, request, *args, **kwargs):
        content = self.get_object()
        content.add_seen_user(self.request.user)
        return Response(status=status.HTTP_204_NO_CONTENT)


class ShareContent(generics.GenericAPIView):
    """
    Convert specific content
    """
    permission_classes = (permissions.IsAuthenticated,)
    serializer_class = ShareContentSerializer
    queryset = Content.objects.all()
    lookup_field = 'id'
    lookup_url_kwarg = 'content_id'

    def get_klass(self, klass_id):
        klass = get_object_or_404(
            Class.objects.all(),
            id=klass_id,
        )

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
