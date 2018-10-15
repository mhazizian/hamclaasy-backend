from django.shortcuts import get_object_or_404
from rest_framework import generics, exceptions, status
from rest_framework.pagination import LimitOffsetPagination
from rest_framework.response import Response

from apps.conversation.models import Conversation
from apps.conversation.serializers import ConversationSerializer, GroupMessageSerializer, \
    ConversationTeacherDetailSerializer
from apps.klass.models import Class
from apps.user.permissions import TeacherPermission, ClassOwnerPermission, ConversationPermission

class ConversatinoPaginator(LimitOffsetPagination):
    default_limit = 60


class TeacherPerClassConversationList(generics.ListAPIView):
    """
    List all of teacher's conversations
    """
    permission_classes = (TeacherPermission,)
    serializer_class = ConversationSerializer
    pagination_class = ConversatinoPaginator
    lookup_url_kwarg = 'class_id'

    def get_klass(self):
        klass = get_object_or_404(
            Class.objects.all(),
            id=self.kwargs[self.lookup_url_kwarg],
        )
        if not ClassOwnerPermission.has_perm(self.request.user, klass):
            raise exceptions.PermissionDenied()
        return klass

    def get_queryset(self):
        klass = self.get_klass()
        return Conversation.objects.filter(klass=klass)


class GroupMessage(generics.CreateAPIView):
    """
    Send message to a list of parents
    """
    permission_classes = (TeacherPermission,)
    serializer_class = GroupMessageSerializer
    lookup_url_kwarg = 'class_id'

    def get_klass(self):
        klass = get_object_or_404(
            Class.objects.all(),
            id=self.kwargs[self.lookup_url_kwarg],
        )
        if not ClassOwnerPermission.has_perm(self.request.user, klass):
            raise exceptions.PermissionDenied()
        return klass

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        klass = self.get_klass()

        Conversation.send_group_messages(
            sender=request.user,
            klass_id=klass.id,
            students_id=serializer.validated_data['students_id'],
            text=serializer.validated_data['text'],
        )

        return Response(status=status.HTTP_204_NO_CONTENT)


class ConversationTeacherDetail(generics.RetrieveAPIView):
    permission_classes = (TeacherPermission, ConversationPermission,)
    serializer_class = ConversationTeacherDetailSerializer
    queryset = Conversation.objects.all()
    lookup_field = 'id'
    lookup_url_kwarg = 'conversation_id'
