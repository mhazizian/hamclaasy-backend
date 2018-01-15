from rest_framework import generics, exceptions
from rest_framework.generics import get_object_or_404

from apps.klass.models import Class
from apps.post.models import Post
from apps.user.permissions import StudentPermission, ClassStudentPermission, StudentPostPermission
from ..serializers import StudentPostSerializer


class StudentPostList(generics.ListAPIView):
    """
    List all of class's posts, or create a new post.
    """
    permission_classes = (StudentPermission,)

    serializer_class = StudentPostSerializer
    lookup_field = 'id'
    lookup_url_kwarg = 'class_id'

    def get_klass(self):
        klass = get_object_or_404(
            Class.objects.all(),
            id=self.kwargs[self.lookup_url_kwarg],
        )

        if not ClassStudentPermission.has_perm(self.request.user, klass):
            raise exceptions.PermissionDenied()
        # self.check_object_permissions(self.request, klass)

        return klass

    def get_queryset(self):
        klass = self.get_klass()

        post_type = self.request.query_params.get('type', None)
        return klass.posts.filter(type=post_type).order_by('-create_date')


class StudentPostDetail(generics.RetrieveAPIView):
    """
    Retrieve a post instance.
    """
    permission_classes = (StudentPermission, StudentPostPermission)
    queryset = Post.objects.all()
    serializer_class = StudentPostSerializer

    lookup_field = 'id'
    lookup_url_kwarg = 'post_id'
