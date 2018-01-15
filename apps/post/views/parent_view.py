from rest_framework import generics, exceptions
from rest_framework.generics import get_object_or_404

from apps.klass.models import Class
from apps.post.models import Post
from apps.user.permissions import ParentPermission, ClassParentPermission, ParentPostPermission
from ..serializers import ParentPostSerializer


class ParentClassPostList(generics.ListAPIView):
    """
    List all of class's posts, or create a new post.
    """
    permission_classes = (ParentPermission,)

    serializer_class = ParentPostSerializer
    lookup_field = 'id'
    lookup_url_kwarg = 'class_id'

    def get_klass(self):
        klass = get_object_or_404(
            Class.objects.all(),
            id=self.kwargs[self.lookup_url_kwarg],
        )

        if not ClassParentPermission.has_perm(self.request.user, klass):
            raise exceptions.PermissionDenied()
        # self.check_object_permissions(self.request, klass)

        return klass

    def get_queryset(self):
        klass = self.get_klass()

        post_type = self.request.query_params.get('type', None)
        return klass.posts.filter(type=post_type).order_by('-create_date')


class ParentPostDetail(generics.RetrieveAPIView):
    """
    Retrieve a post instance.
    """
    permission_classes = (ParentPermission, ParentPostPermission)
    queryset = Post.objects.all()
    serializer_class = ParentPostSerializer

    lookup_field = 'id'
    lookup_url_kwarg = 'post_id'


class ParentPostsList(generics.ListAPIView):
    """
    List all of class's posts, or create a new post.
    """
    permission_classes = (ParentPermission,)

    serializer_class = ParentPostSerializer
    lookup_field = 'id'
    lookup_url_kwarg = 'child_id'

    def get_child(self):
        child = get_object_or_404(
            self.request.user.childes.all(),
            id=self.kwargs[self.lookup_url_kwarg],
        )
        return child

    def get_queryset(self):
        klass_list = [klass.id for klass in self.get_child().joined_classes.all()]

        post_type = self.request.query_params.get('type', None)
        return Post.objects.filter(klass_id__in=klass_list, type=post_type).order_by('-create_date')
