from rest_framework import generics, exceptions
from rest_framework.generics import get_object_or_404

from apps.klass.models import Class
from apps.post.models import Post
from apps.user.permissions import TeacherPermission, ClassOwnerPermission
from .serializers import PostSerializer


class TeacherPostList(generics.ListCreateAPIView):
    """
    List all of class's posts, or create a new post.
    """
    permission_classes = (TeacherPermission,)
    # permission_classes = (TeacherPermission, ClassOwnerPermission)

    serializer_class = PostSerializer
    lookup_field = 'id'
    lookup_url_kwarg = 'class_id'

    def get_klass(self):
        klass = get_object_or_404(
            Class.objects.all(),
            id=self.kwargs[self.lookup_url_kwarg],
        )
        self.check_object_permissions(self.request, klass)
        return klass

    def get_queryset(self):
        klass = self.get_klass()

        post_type = self.request.query_params.get('type', None)
        return klass.posts.filter(type=post_type)

    def perform_create(self, serializer):
        serializer.save(writer=self.request.user, klass=self.get_klass())
