from rest_framework import generics, permissions, exceptions, status
from rest_framework.generics import get_object_or_404, GenericAPIView
from rest_framework.response import Response

from apps.conversation.models import Conversation, Message
from apps.conversation.serializers import MessageSerializer, \
    ConversationSerializer
from apps.user.permissions import TeacherOrParentOrManagerPermission, \
    ConversationPermission, ParentPermission, MessageOwnerPermission
from utils import exc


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
        if not ConversationPermission.has_perm(self.request.user, conversation):
            raise exceptions.PermissionDenied()

        return conversation

    def get_queryset(self):
        return self.get_conversation().messages.all().order_by('-create_date')

    def perform_create(self, serializer):
        conversation = self.get_conversation()

        # TODO: apply this limit in DataBase as well
        # TODO: send max message len in init API
        if len(serializer.validated_data['text']) > 1000:
            raise exc.MessageTooLongException

        serializer.save(sender=self.request.user, conversation=conversation)


class MessageDetail(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = (permissions.IsAuthenticated, MessageOwnerPermission)
    serializer_class = MessageSerializer
    lookup_field = 'id'
    lookup_url_kwarg = 'message_id'
    queryset = Message.objects.all()

    def perform_destroy(self, instance):
        instance.mark_as_deleted()


class SeeConversation(GenericAPIView):
    """
    Update last seen date for current user
    """
    permission_classes = (TeacherOrParentOrManagerPermission,)
    lookup_field = 'id'
    lookup_url_kwarg = 'conversation_id'
    queryset = Conversation.objects.all()
    serializer_class = ConversationSerializer

    def post(self, request, *args, **kwargs):
        conversation = self.get_object()
        conversation.update_last_seen(request.user)
        return Response(status=status.HTTP_204_NO_CONTENT)


class ConversationDetail(generics.RetrieveAPIView):
    permission_classes = (ParentPermission, ConversationPermission)
    serializer_class = ConversationSerializer
    queryset = Conversation.objects.all()
    lookup_field = 'id'
    lookup_url_kwarg = 'conversation_id'
