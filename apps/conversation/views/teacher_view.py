from django.shortcuts import get_object_or_404
from rest_framework import generics, exceptions, status, views
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated

from apps.conversation.models import Conversation, ConversationMembers
from apps.conversation.serializers import ConversationSerializer, GroupMessageSerializer, \
    ConversationTeacherDetailSerializer
from apps.conversation.views.conversation_view import perform_check
from apps.klass.models import Class
from apps.user.permissions import TeacherPermission, ClassOwnerOrCoTeacherPermission, ConversationPermission, \
    CoTeacherConversationPermission
from utils.pagination_classes import LimitOffsetWithLargerPagePagination


class TeacherPerClassConversationList(generics.ListAPIView):
    """
    List all of teacher's conversations
    """
    permission_classes = (TeacherPermission,)
    serializer_class = ConversationSerializer
    pagination_class = LimitOffsetWithLargerPagePagination
    lookup_url_kwarg = 'class_id'

    def get_klass(self):
        klass = get_object_or_404(
            Class.objects.all(),
            id=self.kwargs[self.lookup_url_kwarg],
        )
        if not CoTeacherConversationPermission.has_perm(self.request.user, klass, self.request):
            raise exceptions.PermissionDenied()
        return klass

    def get_queryset(self):
        klass = self.get_klass()
        return Conversation.objects.filter(klass=klass)


class GroupMessage(generics.CreateAPIView):
    """
    Send message to a list of parents
    """
    permission_classes = (CoTeacherConversationPermission, TeacherPermission)
    serializer_class = GroupMessageSerializer
    lookup_url_kwarg = 'class_id'
    lookup_field = 'id'
    queryset = Class.objects.all()

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        klass = self.get_object()

        perform_check(serializer)

        Conversation.send_group_messages(
            sender=request.user,
            klass_id=klass.id,
            students_id=serializer.validated_data['students_id'],
            text=serializer.validated_data['text'],
            type_code=serializer.validated_data['type_code'],
        )

        return Response(status=status.HTTP_204_NO_CONTENT)


class ConversationTeacherDetail(generics.RetrieveAPIView):
    permission_classes = (TeacherPermission, ConversationPermission,)
    serializer_class = ConversationTeacherDetailSerializer
    queryset = Conversation.objects.all()
    lookup_field = 'id'
    lookup_url_kwarg = 'conversation_id'


class MismatchKlassUnreadMessage(views.APIView):
    permission_classes = (IsAuthenticated, ClassOwnerOrCoTeacherPermission)

    def get(self, request, *args, **kwargs):
        klass = self.get_klass()
        unread_count = ConversationMembers.calculate_teacher_unread_count(teacher=self.request.user, klass=klass)
        klass.new_message_count = unread_count
        klass.save()
        return Response(status=204)

    def get_klass(self):
        klass = get_object_or_404(Class, id=self.kwargs['class_id'])
        self.check_object_permissions(self.request, klass)
        return klass
