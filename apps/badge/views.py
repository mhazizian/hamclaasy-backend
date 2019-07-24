from rest_framework import generics, exceptions, status
from rest_framework.generics import get_object_or_404
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.settings import api_settings

from apps.badge.models import UserBadge, GroupBadge, Badge
from apps.badge.serializers import BadgeSerializer, BadgeRelationForStudentSerializer, BadgeRelationForGroupSerializer, \
    BadgeCountsForStudentSerializer, BadgeRelationForStudentWithBadgeInfoSerializer, \
    BadgeIDSerializer
from apps.group.models import Group
from apps.klass.models import Class
from apps.user.models import User
from apps.user.permissions import ClassPermission, ClassOwnerPermission, ParentPermission, EditBadgePermission, \
    TeacherPermission, ActionOnBadgeInsideClassPermission
from utils import exc


class ClassBadgeList(generics.ListCreateAPIView):
    """
    List all of class's badges, or create a new badge.
    """
    permission_classes = (IsAuthenticated,)
    serializer_class = BadgeSerializer
    lookup_field = 'id'
    lookup_url_kwarg = 'class_id'

    # TODO disable pagination for this view
    # pagination_class = None

    def _get_klass(self):
        klass = get_object_or_404(
            Class.objects.all(),
            id=self.kwargs[self.lookup_url_kwarg],
        )
        return klass

    def get_klass(self):
        klass = self._get_klass()
        if not ClassPermission.has_perm(self.request.user, klass):
            raise exceptions.PermissionDenied()
        return klass

    def get_klass_as_admin(self):
        klass = self._get_klass()
        if not ActionOnBadgeInsideClassPermission.has_create_perm(self.request.user, klass):
            raise exceptions.PermissionDenied()
        return klass

    def get_queryset(self):
        klass = self.get_klass()
        return klass.badges.all().order_by('-create_date')

    def perform_create(self, serializer):
        klass = self.get_klass_as_admin()
        serializer.save(klass=klass, creator=self.request.user)


class BadgeDetail(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = (TeacherPermission, EditBadgePermission)
    serializer_class = BadgeSerializer
    lookup_field = 'id'
    lookup_url_kwarg = 'badge_id'
    queryset = Badge.objects.all()


class ClassBadgeForParentList(generics.ListAPIView):
    """
    List all of class's badges, or create a new badge.
    """
    permission_classes = (ParentPermission,)
    serializer_class = BadgeSerializer
    lookup_field = 'id'
    lookup_url_kwarg = 'child_id'
    pagination_class = None

    def get_child(self):
        child = get_object_or_404(
            self.request.user.childes.all(),
            id=self.kwargs[self.lookup_url_kwarg],
        )
        return child

    def get_queryset(self):
        return Badge.objects.filter(klass_id__in=self.get_child().joined_classes_list)


class ClassStudentBadgesListCreateDelete(generics.ListCreateAPIView, generics.DestroyAPIView):
    """
    List all of a students badges in a class or assign badge to student.
    """
    permission_classes = (IsAuthenticated,)
    serializer_class = BadgeRelationForStudentSerializer
    lookup_field = 'id'
    lookup_url_kwarg = 'class_id'
    lookup_url_kwarg_student = 'student_id'
    pagination_class = None

    def _get_klass(self):
        klass = get_object_or_404(
            Class.objects.all(),
            id=self.kwargs[self.lookup_url_kwarg],
        )
        return klass

    def get_klass(self):
        klass = self._get_klass()
        if not ClassPermission.has_perm(self.request.user, klass):
            raise exceptions.PermissionDenied()
        return klass

    def get_klass_as_admin(self):
        klass = self._get_klass()
        if not ActionOnBadgeInsideClassPermission.has_assign_perm(self.request.user, klass):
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

    def get_student(self, klass):
        if not klass.students.filter(id=self.get_student_id()).exists():
            raise exc.StudentIsNotInClassException
        student = User.objects.get(id=self.get_student_id())
        return student

    def get_badge(self, serializer, klass):
        badge = serializer.validated_data['badge']
        if badge.klass_id != klass.id:
            raise exc.BadgeDoesNotMatchWithClassException

        return badge

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer_class()(data=request.data)
        serializer.is_valid(raise_exception=True)

        klass = self.get_klass_as_admin()
        student = self.get_student(klass=klass)
        badge = self.get_badge(serializer=serializer, klass=klass)

        user_badge = badge.assign_to_user(user=student, assigner=self.request.user)
        return Response(
            self.get_serializer_class()(instance=user_badge).data,
            status=status.HTTP_200_OK
        )

    def destroy(self, request, *args, **kwargs):
        serializer = BadgeIDSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        klass = self.get_klass_as_admin()
        student = self.get_student(klass=klass)
        try:
            badge = UserBadge.objects.get(id=serializer.validated_data['id'], user=student, klass=klass)
        except:
            raise exc.BadgeDoesNotExistException

        badge.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class ChildBadgesList(generics.ListAPIView):
    """
    List all of a students badges in a class.
    """
    permission_classes = (ParentPermission,)
    serializer_class = BadgeRelationForStudentSerializer
    lookup_field = 'id'
    lookup_url_kwarg = 'child_id'
    pagination_class = None

    def get_child_id(self):
        return self.kwargs[self.lookup_url_kwarg]

    def get_queryset(self):
        if not self.request.user.childes.filter(id=self.get_child_id()).exists():
            raise exceptions.PermissionDenied()

        queryset = UserBadge.objects.filter(
            user_id=self.get_child_id()
        )
        return queryset


class ChildBadgesWithBadgeInfoList(ChildBadgesList):
    serializer_class = BadgeRelationForStudentWithBadgeInfoSerializer
    pagination_class = api_settings.DEFAULT_PAGINATION_CLASS


class ChildBadgesListCount(generics.ListAPIView):
    """
    List all of a students badges in a class.
    """
    permission_classes = (ParentPermission,)
    serializer_class = BadgeCountsForStudentSerializer
    lookup_field = 'id'
    lookup_url_kwarg = 'child_id'
    pagination_class = None

    def get_child_id(self):
        return self.kwargs[self.lookup_url_kwarg]

    def get_queryset(self):
        if not self.request.user.childes.filter(id=self.get_child_id()).exists():
            raise exceptions.PermissionDenied()

        queryset = UserBadge.get_child_badge_count(
            child_id=self.get_child_id()
        )
        return queryset


class ClassStudentBadgesCount(generics.ListAPIView):
    """
    List all of a students badges in a class.
    """
    permission_classes = (IsAuthenticated,)
    serializer_class = BadgeCountsForStudentSerializer

    def get_queryset(self):
        if not ClassPermission.has_perm(
                self.request.user,
                get_object_or_404(
                    Class.objects.all(),
                    id=self.kwargs['class_id']
                )
        ):
            raise exceptions.PermissionDenied()

        queryset = UserBadge.get_badge_count(
            klass_id=self.kwargs['class_id'],
            student_id=self.kwargs['student_id'],
        )

        return queryset


class GroupBadgesListCreateDestroy(generics.ListCreateAPIView, generics.DestroyAPIView):
    """
    List all of group's badges, or assign a new badge to group.
    """
    permission_classes = (IsAuthenticated,)
    serializer_class = BadgeRelationForGroupSerializer
    lookup_field = 'group_id'
    lookup_url_kwarg = 'group_id'

    def get_group_id(self):
        return self.kwargs[self.lookup_url_kwarg]

    def get_group(self):
        group = get_object_or_404(
            Group.objects.all(),
            id=self.get_group_id()
        )
        if not ActionOnBadgeInsideClassPermission.has_assign_perm(self.request.user, group.klass):
            raise exceptions.PermissionDenied()
        return group

    def get_queryset(self):
        queryset = GroupBadge.objects.filter(
            group_id=self.get_group_id()
        )
        klass = self.get_group().klass

        if not ClassPermission.has_perm(self.request.user, klass):
            return exceptions.PermissionDenied()

        return queryset

    def get_badge(self, serializer, group):
        badge = serializer.validated_data['badge']
        if badge.klass_id != group.klass_id:
            raise exc.BadgeDoesNotMatchWithClassException

        return badge

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer_class()(data=request.data)
        serializer.is_valid(raise_exception=True)

        group = self.get_group()
        badge = self.get_badge(serializer=serializer, group=group)

        group_badge = badge.assign_to_group(group=group, assigner=self.request.user)

        return Response(
            self.get_serializer_class()(instance=group_badge).data,
            status=status.HTTP_200_OK,
        )

    def destroy(self, request, *args, **kwargs):
        serializer = BadgeIDSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        group = self.get_group()
        try:
            badge = GroupBadge.objects.get(id=serializer.validated_data['id'], group=group)
        except:
            raise exc.BadgeDoesNotExistException

        badge.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class GroupBadgesCount(generics.ListAPIView):
    """
    List all of a students badges in a class or assign badge to student.
    """
    permission_classes = (IsAuthenticated,)
    serializer_class = BadgeCountsForStudentSerializer

    def get_queryset(self):
        if not ClassPermission.has_perm(
                self.request.user,
                get_object_or_404(
                    GroupBadge.objects.all(),
                    group_id=self.kwargs['group_id']).group.klass
        ):
            raise exceptions.PermissionDenied()
        queryset = GroupBadge.get_badge_count(
            group_id=self.kwargs['group_id']
        )
        return queryset


class DeleteUserBadge(generics.DestroyAPIView):
    permission_classes = [IsAuthenticated, TeacherPermission, ClassOwnerPermission]
    serializer_class = BadgeRelationForGroupSerializer
    queryset = UserBadge.objects.all()
    lookup_field = 'id'
    lookup_url_kwarg = 'user_badge_id'

    def get_object(self):
        user_badge = get_object_or_404(UserBadge, id=self.kwargs['user_badge_id'])
        self.check_object_permissions(self.request, user_badge.klass)
        return user_badge
