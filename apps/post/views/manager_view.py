from rest_framework import generics, exceptions
from rest_framework.generics import get_object_or_404

from apps.klass.models import Class
from apps.post.models import Post
from apps.post.serializers import ManagerPostSerializer
from apps.school.models import School
from apps.school.permissions import ManagerPermission, ManagerSchoolPermission, ManagerClassPermission
from apps.user.permissions import ManagerPostPermission


class ManagerSchoolPostList(generics.ListAPIView):
    permission_classes = (ManagerPermission,)
    serializer_class = ManagerPostSerializer
    lookup_field = 'id'
    lookup_url_kwarg = 'school_id'

    def get_school(self):
        school = get_object_or_404(
            School.objects.all(),
            id=self.kwargs[self.lookup_url_kwarg],
        )

        if not ManagerSchoolPermission.has_perm(self.request.user, school):
            raise exceptions.PermissionDenied()
        return school

    def get_queryset(self):
        posts = Post.objects.filter(
            klass__school=self.get_school(),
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
