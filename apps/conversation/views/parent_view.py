from rest_framework import generics
from rest_framework.generics import get_object_or_404
from rest_framework.permissions import IsAuthenticated

from apps.klass.models import Class
from apps.conversation.models import Conversation
from apps.conversation.serializers import ConversationSerializer, ManagerClassConversation
from apps.user.permissions import ParentPermission
from utils.pagination_classes import LimitOffsetWithLargerPagePagination
from apps.school.permissions import ManagerClassPermission, ManagerSchoolPermission, ManagerKlassPermission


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


class ManagerClassConversation(generics.ListAPIView):
    permission_classes = (IsAuthenticated, ManagerKlassPermission)
    queryset = Conversation.objects.all()
    serializer_class = ManagerClassConversation
    lookup_field = 'id'
    lookup_url_kwarg = 'class_id'

    def get_queryset(self):
        klass = self.get_klass()
        qs = Conversation.objects.filter(klass=klass)
        return qs

    def get_klass(self):
        klass = get_object_or_404(Class, id=self.kwargs['class_id'])
        self.check_object_permissions(self.request, klass)
        return klass

    def get_serializer_context(self):
        return {'request': self.request}
