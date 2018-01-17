from rest_framework import generics, permissions
from rest_framework.generics import get_object_or_404

from apps.conversation.models import Conversation
from apps.conversation.serializers import MessageSerializer


class MessageList(generics.ListCreateAPIView):
    """
    List all of conversation's messages
    """
    permission_classes = (permissions.IsAuthenticated,)
    serializer_class = MessageSerializer

    lookup_field = 'id'
    lookup_url_kwarg = 'conversation_id'

    def get_conversation(self):
        conversation = get_object_or_404(
            Conversation.objects.all(),
            id=self.kwargs[self.lookup_url_kwarg]
        )
        return conversation

    def get_queryset(self):
        return self.get_conversation().messages.all()

    def perform_create(self, serializer):
        conversation = self.get_conversation()
        serializer.save(sender=self.request.user, conversation=conversation)
