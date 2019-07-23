from rest_framework import generics, exceptions, status
from rest_framework.generics import get_object_or_404
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated

from apps.conversation.serializers import ManagerClassConversationSerializer
from apps.klass.models import Class
from apps.school.models import School
from apps.school.permissions import ManagerClassPermission, ManagerSchoolPermission, ManagerKlassPermission
from apps.conversation.models import Conversation, Message
from apps.file.models import File
from apps.user.permissions import TeacherOrParentOrManagerPermission,ParentPermission, MessageOwnerPermission



class ManagerClassConversation(generics.ListAPIView):
    permission_classes = (IsAuthenticated, ManagerKlassPermission)
    queryset = Conversation.objects.all()
    serializer_class = ManagerClassConversationSerializer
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


class ManagerSchoolClassesConversation(generics.ListAPIView):
    permission_classes = (IsAuthenticated, ManagerSchoolPermission)
    serializer_class = ManagerClassConversationSerializer

    def get_queryset(self):
        school = self.get_school()
        qs = Conversation.objects.filter(klass__school=school)
        return qs

    def get_school(self):
        school = get_object_or_404(School, id=self.kwargs['school_id'])
        self.check_object_permissions(self.request, school)
        return school