from rest_framework import generics, permissions, exceptions, status
from rest_framework.generics import get_object_or_404, GenericAPIView
from rest_framework.response import Response

from apps.conversation.models import Conversation, Message
from apps.conversation.serializers import MessageSerializer, \
    FirstMessageCreateSerializer, FirstMessageGetSerializer, \
    ConversationSerializer, GroupMessageSerializer
from apps.user.permissions import TeacherOrParentPermission, \
    ConversationPermission, create_conversation_permission, TeacherPermission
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
        if len(serializer.validated_data['text']) > 500:
            raise exc.MessageTooLongException
        
        serializer.save(sender=self.request.user, conversation=conversation)


class FirstMessage(generics.CreateAPIView):
    """
    Create the first message of a conversation
    """
    permission_classes = (TeacherOrParentPermission,)
    serializer_class = FirstMessageCreateSerializer

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        if not create_conversation_permission(
                user=self.request.user,
                teacher_id=serializer.validated_data['teacher_id'],
                parent_id=serializer.validated_data['parent_id']
        ):
            raise exceptions.PermissionDenied()

        message = Message.create_first_message(
            text=serializer.validated_data['text'],
            file_uuid=serializer.validated_data['file_uuid'],
            teacher_id=serializer.validated_data['teacher_id'],
            parent_id=serializer.validated_data['parent_id'],
            sender=self.request.user,
        )

        return Response(
            FirstMessageGetSerializer(instance=message).data,
            status=status.HTTP_201_CREATED
        )


class SeeConversaion(GenericAPIView):
    """
    Update last seen date for current user
    """
    permission_classes = (TeacherOrParentPermission,)
    lookup_field = 'id'
    lookup_url_kwarg = 'conversation_id'
    queryset = Conversation.objects.all()
    serializer_class = ConversationSerializer

    def post(self, request, *args, **kwargs):
        conversation = self.get_object()
        conversation.update_last_seen(request.user)
        return Response(status=status.HTTP_204_NO_CONTENT)


class GroupMessage(generics.CreateAPIView):
    """
    Send message to a list of parents
    """
    permission_classes = (TeacherPermission,)
    serializer_class = GroupMessageSerializer

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        teacher = request.user

        for parent_id in serializer.validated_data['parents_id']:
            try:
                conversation = Conversation.objects.get(parent_id=int(parent_id), teacher_id=teacher.id)

                Message.objects.create(
                    sender=teacher,
                    conversation=conversation,
                    text=serializer.validated_data['text'],
                    file_uuid=serializer.validated_data['file_uuid'],
                )
            except Conversation.DoesNotExist:
                pass
            except ValueError:
                raise exc.ParametersIsNotValidException

        return Response(status=status.HTTP_204_NO_CONTENT)


class ConversationDetail(generics.RetrieveAPIView):
    permission_classes = (ConversationPermission,)
    serializer_class = ConversationSerializer
    queryset = Conversation.objects.all()
    lookup_field = 'id'
    lookup_url_kwarg = 'conversation_id'
