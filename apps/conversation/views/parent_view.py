from rest_framework import generics
from rest_framework.generics import get_object_or_404

from apps.conversation.serializers import ConversationSerializer
from apps.user.permissions import ParentPermission


class ParentConversationList(generics.ListAPIView):
    """
    List all of teacher's conversations
    """
    permission_classes = (ParentPermission,)
    serializer_class = ConversationSerializer

    def get_queryset(self):
        return self.request.user.conversations_as_parent.all().order_by('-last_message_time')


class ParentPerChildConversationList(generics.ListAPIView):
    """
    List all of parent's conversations related to given child
    """
    permission_classes = (ParentPermission,)
    serializer_class = ConversationSerializer
    lookup_url_kwarg = 'child_id'

    def get_child(self):
        child = get_object_or_404(
            self.request.user.childes.all(),
            id=self.kwargs[self.lookup_url_kwarg],
        )
        return child

    def get_queryset(self):
        child = self.get_child()

        return self.request.user \
            .conversations_as_parent \
            .filter(teacher_id__in=child.joined_classes_teacher_list) \
            .order_by('-last_message_time')
