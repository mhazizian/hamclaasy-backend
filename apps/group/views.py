from rest_framework import generics

from apps.group.models import Group
from apps.group.serializers import GroupSerializer


class GroupList(generics.ListCreateAPIView):
    """
    List all of user's classes, or create a new class.
    """
    # permission_classes = (,)
    serializer_class = GroupSerializer

    def get_queryset(self):
        return Group.objects.all()

    def perform_create(self, serializer):
        serializer.save(creator=self.request.user)
