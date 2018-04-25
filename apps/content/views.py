from rest_framework import generics, permissions

from apps.content.models import Content
from apps.content.serializers import ContentSerializer


class ContentList(generics.ListAPIView):
    """
    List all of class's posts, or create a new post.
    """
    permission_classes = (permissions.IsAuthenticated,)
    serializer_class = ContentSerializer
    queryset = Content.objects.all().order_by('-create_date')


class ContentDetail(generics.RetrieveAPIView):
    """
    List all of class's posts, or create a new post.
    """
    permission_classes = (permissions.IsAuthenticated,)
    serializer_class = ContentSerializer
    queryset = Content.objects.all()
    lookup_field = 'id'
    lookup_url_kwarg = 'content_id'
