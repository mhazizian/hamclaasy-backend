from django.shortcuts import get_object_or_404
from rest_framework import generics, exceptions

from apps.conversation.serializers import ConversationSerializer
from apps.klass.models import Class
from apps.user.permissions import TeacherPermission, ClassOwnerPermission


class TeacherConversationList(generics.ListAPIView):
    """
    List all of teacher's conversations
    """
    permission_classes = (TeacherPermission,)
    serializer_class = ConversationSerializer

    def get_queryset(self):
        return self.request.user.conversations_as_teacher.all().order_by('-last_message_time')


class TeacherPerClassConversationList(generics.ListAPIView):
    """
    List all of teacher's conversations
    """
    permission_classes = (TeacherPermission,)
    serializer_class = ConversationSerializer
    lookup_field = 'id'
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

        return self.request.user \
            .conversations_as_teacher \
            .filter(parent_id__in=klass.parents_list) \
            .order_by('-last_message_time')
