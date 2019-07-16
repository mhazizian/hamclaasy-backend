from rest_framework import generics, exceptions, status
from rest_framework.generics import get_object_or_404
from rest_framework.permissions import IsAuthenticated
from rest_framework.settings import api_settings

from apps.note.models import Note
from apps.note.serializers import NoteSerializer

from apps.user.models import User
from apps.user.permissions import RelatedToStudentNotePermission, ParentPermission, ParentChildPermission

from apps.klass.models import Class


class ClassStudentNotesRetrieveUpdateDestroy(generics.RetrieveUpdateDestroyAPIView):
    """
    retrieve, update or delete a existing note in a specific class
    """
    permission_classes = (IsAuthenticated, RelatedToStudentNotePermission)
    serializer_class = NoteSerializer
    queryset = Note.objects.all()
    lookup_field = 'id'
    lookup_url_kwarg = 'note_id'

    def get_object(self):
        note = self.get_note()
        klass = note.klass
        self.check_object_permissions(self.request, klass)
        return note

    def get_note(self):
        note_id = self.kwargs['note_id']
        note = get_object_or_404(Note.objects.all(), id=note_id)
        return note


class ClassStudentNotesListCreate(generics.ListCreateAPIView):
    """
    create a new note for a student in specific class or get list of student's note related to a class .
    """
    permission_classes = (IsAuthenticated, RelatedToStudentNotePermission)
    serializer_class = NoteSerializer
    queryset = Note.objects.all()
    lookup_field = 'id'
    lookup_url_kwarg_class = 'class_id'
    lookup_url_kwarg_student = 'student_id'

    def get_queryset(self):
        klass = self.get_klass()
        self.check_object_permissions(self.request, klass)
        student = self.get_student()
        qs = Note.objects.filter(klass=klass, student=student)
        return qs

    def get_student(self):
        student_id = self.kwargs['student_id']
        student = get_object_or_404(User.objects.all(), id=student_id)
        return student

    def get_klass(self):
        class_id = self.kwargs['class_id']
        klass = get_object_or_404(Class.objects.all(), id=class_id)
        return klass

    def perform_create(self, serializer):
        klass = self.get_klass()
        self.check_object_permissions(self.request, klass)
        student = self.get_student()
        serializer.save(klass=klass, student=student, creator=self.request.user)
        note = Note.objects.get(id=serializer.data['id'])
        Note.send_notification_to_parents(student, note)


class StudentNote(generics.ListAPIView):
    permission_classes = (IsAuthenticated, ParentPermission, ParentChildPermission)
    serializer_class = NoteSerializer
    lookup_field = 'id'
    lookup_url_kwarg = 'Student_id'
    pagination_class = api_settings.DEFAULT_PAGINATION_CLASS

    def get_queryset(self):
        student_id = self.kwargs['student_id']
        student = self.get_student(student_id)
        self.check_object_permissions(request=self.request, obj=student)
        qs = Note.objects.filter(student_id=student_id)
        return qs

    @staticmethod
    def get_student(student_id):
        student = get_object_or_404(User.objects.all(), id=student_id)
        return student
