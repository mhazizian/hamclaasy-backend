from django.db.models import Q
from rest_framework import generics, status
from rest_framework.generics import get_object_or_404
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.group.models import Group
from apps.group.serializers import GroupDetailSerializer, GroupListSerializer, \
    GroupMembershipSerializer
from apps.klass.models import Class, ClassCoTeacherMembership
from apps.user.models import User
from apps.user.permissions import GroupPermission, \
    TeacherPermission, ActionOnGroupsInsideClassPermission, \
    BasedOnGroupObjectActionOnGroupsPermission
from utils import exc


class GroupList(generics.ListAPIView):
    """
    List all of user's groups, or create a new group.
    """
    serializer_class = GroupListSerializer
    permission_classes = (TeacherPermission, )

    def get_queryset(self):
        co_teacher_memberships = ClassCoTeacherMembership.objects.filter(co_teacher=self.request.user)
        return Group.objects.filter(
            Q(klass_id__in=self.request.user.owned_classes)
            or Q(klass_id__in=[membership.klass_id for membership in co_teacher_memberships])
        ).order_by('-create_date')


class ClassGroupList(generics.ListCreateAPIView):
    """
    List all of user's groups, or create a new group.
    """
    permission_classes = (TeacherPermission, ActionOnGroupsInsideClassPermission,)

    serializer_class = GroupListSerializer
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
        return klass.groups.all().order_by('-create_date')

    def perform_create(self, serializer):
        klass = self.get_klass()
        serializer.save(klass=klass, creator=self.request.user)


class GroupDetail(generics.RetrieveAPIView):
    """
    List all of user's groups, or create a new group.
    """
    permission_classes = (IsAuthenticated, GroupPermission,)
    serializer_class = GroupDetailSerializer
    queryset = Group.objects.all()
    lookup_field = 'id'
    lookup_url_kwarg = 'group_id'


class GroupAdminDetail(generics.RetrieveUpdateDestroyAPIView):
    """
    List all of user's groups, or create a new group.
    """
    permission_classes = (TeacherPermission, BasedOnGroupObjectActionOnGroupsPermission,)
    serializer_class = GroupDetailSerializer
    queryset = Group.objects.all()
    lookup_field = 'id'
    lookup_url_kwarg = 'group_id'

    def update(self, request, *args, **kwargs):
        serializer = GroupDetailSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            updated_members = [int(member_id) for member_id in serializer.validated_data['updated_members']]
        except ValueError:
            raise exc.ParametersIsNotValidException

        group = self.get_object()
        group.title = serializer.validated_data['title']

        for member in group.members.all():
            if not (member in updated_members):
                group.remove_member(member.id)
        for new_member_id in updated_members:
            group.add_member(User.objects.get(id=new_member_id))

        group.save()
        return Response(GroupDetailSerializer(instance=group).data, status=status.HTTP_200_OK)


class GroupMembership(generics.DestroyAPIView):
    """
    Group membership endpoint
    """
    permission_classes = (TeacherPermission, BasedOnGroupObjectActionOnGroupsPermission,)
    # serializer_class = GroupMembershipSerializer
    queryset = Group.objects.all()
    lookup_field = 'id'
    lookup_url_kwarg = 'group_id'

    def get_user(self):
        user = get_object_or_404(
            User.objects.all(),
            id=self.kwargs['user_id'],
        )
        return user

    def perform_destroy(self, instance):
        instance.remove_member(self.get_user())


class GroupAddMember(generics.CreateAPIView):
    """
    Add member to group on post method
    """
    permission_classes = (TeacherPermission, BasedOnGroupObjectActionOnGroupsPermission,)
    serializer_class = GroupMembershipSerializer
    queryset = Group.objects.all()
    lookup_field = 'id'
    lookup_url_kwarg = 'group_id'

    def perform_create(self, serializer):
        group = self.get_object()
        user = get_object_or_404(
            User.objects.all(),
            id=serializer.validated_data['user_id'],
        )
        group.add_member(user)
