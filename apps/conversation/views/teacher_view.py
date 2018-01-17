from rest_framework import generics

from apps.conversation.serializers import ConversationSerializer
from apps.user.permissions import TeacherPermission


class TeacherConversationList(generics.ListAPIView):
    """
    List all of teacher's conversations
    """
    permission_classes = (TeacherPermission,)
    serializer_class = ConversationSerializer

    def get_queryset(self):
        return self.request.user.conversations_as_teacher.all().order_by('-last_message_time')
