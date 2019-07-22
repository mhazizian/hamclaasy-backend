from rest_framework import generics, permissions, exceptions, status
from rest_framework.generics import get_object_or_404, GenericAPIView
from rest_framework.response import Response

from apps.conversation.models import Conversation, Message
from apps.conversation.serializers import MessageSerializer, \
    ConversationSerializer
from apps.file.models import File
from apps.user.permissions import TeacherOrParentOrManagerPermission, \
    ConversationPermission, ParentPermission, MessageOwnerPermission
from utils import exc


def perform_check(serializer):
    AUDIO_TYPES = ('audio/mpeg',)
    IMAGE_TYPES = ('image/jpeg', 'image/png', 'image/bmp', 'image/gif')
    VIDEO_TYPES = ('video/mp4',)

    def check_type(file_types):
        uuid = serializer.validated_data['file_uuid']
        file = get_object_or_404(File, uuid=uuid)
        if not file.meta['MIMEType'] in file_types:
            raise exc.TypeDoesNotMatchFile

    def check_uuid_loss(*args):
        """
        Checks if uuid is received in the request
        """
        if serializer.validated_data['file_uuid']:
            raise exc.TypeDoesNotMatchFile

    def check_have_uuid(*args):
        if not serializer.validated_data['file_uuid']:
            raise exc.TypeDoesNotMatchFile

    if serializer.validated_data['type_code']:
        check_file_types = {
            '1': {
                'func': check_uuid_loss,
                'arg': None
            },
            '2': {
                'func': check_type,
                'arg': ('audio/mpeg',)
            },
            '3': {
                'func': check_type,
                'arg': AUDIO_TYPES
            },
            '4': {
                'func': check_type,
                'arg': IMAGE_TYPES
            },
            '5': {
                'func': check_type,
                'arg': VIDEO_TYPES
            },
            '6': {
                'func': check_have_uuid,
                'arg': None
            },
        }
        check_func = check_file_types[str(serializer.validated_data['type_code'])]['func']
        check_arg = check_file_types[str(serializer.validated_data['type_code'])]['arg']
        check_func(check_arg)
    else:
        if serializer.validated_data['file_uuid']:
            uuid = serializer.validated_data['file_uuid']

            file = get_object_or_404(File, uuid=uuid)
            print(file)
            meta = file.meta
            print(meta)
            mimetype = meta['MIMEType']
            print(mimetype)
            if mimetype in AUDIO_TYPES:
                serializer.validated_data['type_code'] = 3
            elif mimetype in IMAGE_TYPES:
                serializer.validated_data['type_code'] = 4
            elif mimetype in VIDEO_TYPES:
                serializer.validated_data['type_code'] = 5
            else:
                serializer.validated_data['type_code'] = 6
        else:
            serializer.validated_data['type_code'] = 1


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

        perform_check(serializer)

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
