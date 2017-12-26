from rest_framework import generics
from rest_framework.generics import get_object_or_404

from apps.group.models import Group
from apps.group.serializers import GroupSerializer, GroupAdminSerializer, GroupMembershipSerializer
from apps.user.models import User
from apps.user.permissions import GroupAdminPermission, GroupPermission


class GroupList(generics.ListCreateAPIView):
    """
    List all of user's classes, or create a new class.
    """
    serializer_class = GroupAdminSerializer

    def get_queryset(self):
        return Group.objects.filter(creator=self.request.user)


class GroupDetail(generics.RetrieveAPIView):
    """
    List all of user's classes, or create a new class.
    """
    permission_classes = (GroupPermission,)
    serializer_class = GroupSerializer
    queryset = Group.objects.all()
    lookup_field = 'id'
    lookup_url_kwarg = 'group_id'


class GroupAdminDetail(generics.RetrieveUpdateDestroyAPIView):
    """
    List all of user's classes, or create a new class.
    """
    permission_classes = (GroupAdminPermission,)
    serializer_class = GroupAdminSerializer
    queryset = Group.objects.all()
    lookup_field = 'id'
    lookup_url_kwarg = 'group_id'


class GroupMembership(generics.DestroyAPIView):
    """
    Group membership endpoint
    """

    permission_classes = (GroupAdminPermission,)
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
    permission_classes = (GroupAdminPermission,)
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
