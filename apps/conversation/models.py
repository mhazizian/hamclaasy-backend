from django.contrib.postgres.fields import JSONField
from django.db import models
from django.utils import timezone

from apps.file.models import File
from apps.user.models import User


def get_empty_dic():
    return {}


class Conversation(models.Model):
    teacher = models.ForeignKey(User, related_name='conversations_as_teacher')
    parent = models.ForeignKey(User, related_name='conversations_as_parent')

    last_message = JSONField(null=True)

    teacher_last_seen_date = models.DateTimeField(null=True)
    parent_last_seen_date = models.DateTimeField(null=True)

    teacher_unread_message_count = models.IntegerField(default=0)
    parent_unread_message_count = models.IntegerField(default=0)

    def __str__(self):
        return 'conv_members: ({teacher_id}, {parent_id})'.format(conversation_id=self.id,
                                                                  teacher_id=self.teacher_id,
                                                                  parent_id=self.parent_id)


class Message(models.Model):
    text = models.CharField(max_length=600)
    create_date = models.DateTimeField(default=timezone.now)

    sender = models.ForeignKey(User)
    conversation = models.ForeignKey(Conversation, related_name="messages")
    file = models.ForeignKey(File)
