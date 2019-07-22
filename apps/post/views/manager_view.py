from rest_framework import generics, exceptions
from rest_framework.generics import get_object_or_404
from rest_framework.permissions import IsAuthenticated

from apps.school.models import School
from apps.klass.models import Class
from apps.post.models import Post
from apps.post.serializers import ManagerPostSerializer, ManagerClassPostSerializer
from apps.school.permissions import ManagerPermission, ManagerClassPermission, ManagerSchoolPermission,\
    ManagerKlassPermission
from apps.user.permissions import ManagerPostPermission


class ManagerSchoolPostList(generics.ListAPIView):
    permission_classes = (IsAuthenticated, ManagerSchoolPermission)
    serializer_class = ManagerPostSerializer
    lookup_field = 'id'
    lookup_url_kwarg = 'school_id'

    def get_school(self):
        school = get_object_or_404(
            School.objects.all(),
            id=self.kwargs[self.lookup_url_kwarg],
        )
        self.check_object_permissions(self.request, school)
        return school

    def get_queryset(self):
        posts = Post.objects.filter(
            klass__joinrequestschool__school=self.get_school(),
        )
        return posts


class ManagerClassPostList(generics.ListAPIView):
    permission_classes = (ManagerPermission,)
    serializer_class = ManagerPostSerializer
    lookup_field = 'id'
    lookup_url_kwarg = 'class_id'

    def get_klass(self):
        klass = get_object_or_404(
            Class.objects.all(),
            id=self.kwargs[self.lookup_url_kwarg],
        )

        if not ManagerClassPermission.has_perm(self.request.user, klass):
            raise exceptions.PermissionDenied()
        return klass

    def get_queryset(self):
        posts = Post.objects.filter(
            klass=self.get_klass(),
        )
        return posts


class ManagerPostDetail(generics.RetrieveAPIView):
    permission_classes = (ManagerPermission, ManagerPostPermission)
    serializer_class = ManagerPostSerializer
    queryset = Post.objects.all()
    lookup_field = 'id'
    lookup_url_kwarg = 'post_id'


class ManagerListOrCreatPost(generics.ListCreateAPIView):
    """
    Manager can have list of all posts in specific class ro create a new post on it.
    """
    permission_classes = (ManagerKlassPermission,)
    serializer_class = ManagerClassPostSerializer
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
        try:
            post_type = self.request.query_params['type']
        except:
            post_type = 'S'
        return klass.posts.filter(type=post_type).order_by('-create_date')

    def get_serializer_context(self):
        return {'request': self.request}

    def perform_create(self, serializer):
        serializer.save(writer=self.request.user, klass=self.get_klass())
