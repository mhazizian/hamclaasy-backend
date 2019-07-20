from rest_framework import serializers

from apps.user.serializers import BaseUserSerializer
from apps.note.models import Note
from apps.klass.serializers import ClassBasicInfoSerializer


class NoteSerializer(serializers.ModelSerializer):
    creator = BaseUserSerializer(read_only=True)
    klass = ClassBasicInfoSerializer(read_only=True)
    student = BaseUserSerializer(read_only=True)

    class Meta:
        model = Note
        fields = ('id', 'description', 'creator', 'klass', 'student', 'create_date', 'feed_back')


class SimpleNoteSerializer(serializers.ModelSerializer):
    """
    two field ignored : klass and student
    """
    creator = BaseUserSerializer(read_only=True)

    class Meta:
        model = Note
        fields = ('id', 'description', 'creator', 'create_date', 'feed_back')
