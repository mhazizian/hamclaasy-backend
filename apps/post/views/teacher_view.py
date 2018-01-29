from rest_framework import generics, exceptions
from rest_framework.generics import get_object_or_404

from apps.klass.models import Class
from apps.post.models import Post
from apps.user.permissions import TeacherPermission, ClassOwnerPermission, TeacherPostPermission
from ..serializers import TeacherPostSerializer


class TeacherPostList(generics.ListCreateAPIView):
    """
    List all of class's posts, or create a new post.
    """
    permission_classes = (TeacherPermission,)
    serializer_class = TeacherPostSerializer
    lookup_field = 'id'
    lookup_url_kwarg = 'class_id'

    def get_klass(self):
        klass = get_object_or_404(
            Class.objects.all(),
            id=self.kwargs[self.lookup_url_kwarg],
        )

        if not ClassOwnerPermission.has_perm(self.request.user, klass):
            raise exceptions.PermissionDenied()

        return klass

    def get_queryset(self):
        klass = self.get_klass()

        post_type = self.request.query_params.get('type', None)
        return klass.posts.filter(type=post_type).order_by('-create_date')

    def perform_create(self, serializer):
        serializer.save(writer=self.request.user, klass=self.get_klass())


class TeacherPostDetail(generics.RetrieveUpdateDestroyAPIView):
    """
    Retrieve, update or delete a post instance.
    """

    permission_classes = (TeacherPermission, TeacherPostPermission)
    queryset = Post.objects.all()
    serializer_class = TeacherPostSerializer
    lookup_field = 'id'
    lookup_url_kwarg = 'post_id'

    def get_klass(self):
        klass = get_object_or_404(
            Class.objects.all(),
            id=self.kwargs[self.lookup_url_kwarg],
        )

        if not ClassOwnerPermission.has_perm(self.request.user, klass):
            raise exceptions.PermissionDenied()

        return klass

    def perform_update(self, serializer):
        if 'files_uuid' in serializer.validated_data:
            self.get_object().set_files(serializer.validated_data['files_uuid'])

        serializer.save()
