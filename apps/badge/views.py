from rest_framework import generics, exceptions
from rest_framework.generics import get_object_or_404
from rest_framework.permissions import IsAuthenticated

from apps.badge.models import UserBadge
from apps.badge.serializers import BadgeSerializer, BadgeRelationSerializer
from apps.klass.models import Class
from apps.user.permissions import ClassPermission


class ClassBadgeList(generics.ListCreateAPIView):
    """
    List all of class's badges, or create a new badge.
    """
    permission_classes = (IsAuthenticated,)
    serializer_class = BadgeSerializer
    lookup_field = 'id'
    lookup_url_kwarg = 'class_id'

    def get_klass(self):
        klass = get_object_or_404(
            Class.objects.all(),
            id=self.kwargs[self.lookup_url_kwarg],
        )

        if not ClassPermission.has_perm(self.request.user, klass):
            raise exceptions.PermissionDenied()
        return klass

    def get_queryset(self):
        klass = self.get_klass()
        return klass.badges.all()

    def perform_create(self, serializer):
        klass = self.get_klass()
        serializer.save(klass=klass, creator=self.request.user)


class ClassStudentBadgesList(generics.ListCreateAPIView):
    """
    List all of class's badges, or create a new badge.
    """
    permission_classes = (IsAuthenticated,)
    serializer_class = BadgeRelationSerializer
    lookup_field = 'id'
    lookup_url_kwarg = 'class_id'
    lookup_url_kwarg_student = 'student_id'

    def get_klass(self):
        klass = get_object_or_404(
            Class.objects.all(),
            id=self.kwargs[self.lookup_url_kwarg],
        )

        if not ClassPermission.has_perm(self.request.user, klass):
            raise exceptions.PermissionDenied()
        return klass

    def get_student_id(self):
        return self.kwargs[self.lookup_url_kwarg_student]

    def get_queryset(self):
        queryset = UserBadge.objects.filter(
            klass=self.get_klass(),
            user_id=self.get_student_id()
        )
        return queryset

    def perform_create(self, serializer):
        klass = self.get_klass()
        if not klass.students.filter(id=self.get_student_id()):
            pass

        # badge = serializer.validated_data['badge']
        # TODO: check if badge is for this klass
        # TODO: check if student has access to group

        serializer.save(klass=klass, assigner=self.request.user)
