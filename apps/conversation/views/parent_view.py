from rest_framework import generics
from rest_framework.generics import get_object_or_404

from apps.conversation.models import Conversation
from apps.conversation.serializers import ConversationSerializer
from apps.user.permissions import ParentPermission
from utils.pagination_classes import LimitOffsetWithLargerPagePagination


class ParentPerChildConversationList(generics.ListAPIView):
    """
    List all of parent's conversations related to given child
    """
    permission_classes = (ParentPermission,)
    serializer_class = ConversationSerializer
    pagination_class = LimitOffsetWithLargerPagePagination
    lookup_url_kwarg = 'child_id'

    def get_child(self):
        child = get_object_or_404(
            self.request.user.childes.all(),
            id=self.kwargs[self.lookup_url_kwarg],
        )
        return child

    def get_queryset(self):
        child = self.get_child()
        return Conversation.objects.filter(student=child)
