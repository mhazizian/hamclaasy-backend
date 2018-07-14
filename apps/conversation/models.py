from django.contrib.postgres.fields import JSONField
from django.db.models import F
from django.utils import timezone
from django.db import models

from apps.file.models import File
from apps.notification.sender import NotificationSender
from apps.user.models import User
from utils import exc


def get_empty_dic():
    return {}


class MessageManager(models.Manager):
    use_in_migrations = False

    def create(self, sender, conversation, text=None, send_notification=True, **extra_fields):
        if (not text) or text == '':
            raise exc.CreateMessageNoDataException

        message = self.model(
            text=text,
            conversation=conversation,
            sender=sender,
            **extra_fields,
        )

        message.save(using=self._db)
        conversation.add_message(message=message)

        if send_notification:
            message.send_notification()

        return message


class ConversationManager(models.Manager):
    use_in_migrations = False

    def create(self, student, klass, **extra_fields):
        conversation = self.model(
            student=student,
            klass=klass,
            **extra_fields,
        )
        conversation.save(using=self._db)

        # Add default members to conversation:
        ConversationMembers.objects.create(conversation=conversation, user=klass.owner)
        # ConversationMembers.objects.create(conversation=conversation, user=student)

        # Create Welcome message:
        Message.objects.create(
            conversation=conversation,
            text=klass.welcome_message,
            sender=klass.owner,
            send_notification=False
        )

        return conversation


class Conversation(models.Model):
    # TODO : set null=False in production
    klass = models.ForeignKey(
        'klass.Class',
        related_name='conversations',
        db_index=True,
        null=True,
        on_delete=models.CASCADE,
    )
    student = models.ForeignKey(
        'user.User',
        related_name='conversations',
        db_index=True,
        null=True,
        on_delete=models.CASCADE,
    )

    last_message = JSONField(null=True)
    last_message_time = models.DateTimeField(null=True)

    members = models.ManyToManyField(
        'user.User',
        through='ConversationMembers',
        through_fields=('conversation', 'user'),
        related_name="conversations_of_parent",
        blank=True,
    )

    # TODO : delete following fields
    teacher = models.ForeignKey(User, related_name='conversations_as_teacher', null=True)
    parent = models.ForeignKey(User, related_name='conversations_as_parent', null=True)

    teacher_last_seen_date = models.DateTimeField(null=True)
    parent_last_seen_date = models.DateTimeField(null=True)

    teacher_unread_message_count = models.IntegerField(default=0)
    parent_unread_message_count = models.IntegerField(default=0)

    objects = ConversationManager()

    class Meta:
        unique_together = ("klass", "student")
        ordering = ['-last_message_time']

    def unread_count(self, user):
        try:
            participant_detail = ConversationMembers.objects.get(conversation=self, user=user)
        except ConversationMembers.DoesNotExist:
            raise exc.UserNotInConversationException

        return participant_detail.unread_count

    def add_message(self, message):
        self.last_message = {
            'text': message.text,
            'sender_id': message.sender_id,
        }
        self.last_message_time = message.create_date

        ConversationMembers.objects \
            .filter(conversation=self) \
            .exclude(user_id=message.sender_id) \
            .update(unread_count=F('unread_count') + 1)

        self.save()

        # TODO : implement for decreasing unread_count

        # if message.sender_id == self.teacher_id:
        #     self.teacher_unread_message_count = 0
        #     self.parent_unread_message_count += 1
        #
        #     self.parent.new_parent_message_count += 1
        #     self.parent.save()
        #
        #     self.teacher_last_seen_date = message.create_date

    def update_last_seen(self, user):
        try:
            participant_detail = ConversationMembers.objects.get(conversation=self, user=user)
        except ConversationMembers.DoesNotExist:
            raise exc.UserNotInConversationException

        # TODO : implement for decreasing unread_count

        participant_detail.unread_count = 0
        participant_detail.last_seen_date = timezone.now()
        participant_detail.save()

        # if user.id == self.teacher_id:
        #     self.teacher_last_seen_date = timezone.now()
        #
        #     self.teacher.new_teacher_message_count -= self.teacher_unread_message_count
        #     self.teacher.save()
        #
        #     self.teacher_unread_message_count = 0

    def __str__(self):
        return 'conv_detail: (klass_id: {klass_id}, student: {student_id})'.format(
            conversation_id=self.id,
            klass_id=self.klass_id,
            student_id=self.student_id
        )

    @classmethod
    def send_group_messages(cls, sender, klass_id, students_id, text):
        for student_id in students_id:
            try:
                conversation = cls.objects.get(klass_id=klass_id, student_id=int(student_id))

                Message.objects.create(
                    sender=sender,
                    conversation=conversation,
                    text=text,
                )
            except Conversation.DoesNotExist:
                pass
            except ValueError:
                raise exc.ParametersIsNotValidException


class Message(models.Model):
    text = models.CharField(max_length=1000, null=True, default=None)
    create_date = models.DateTimeField(default=timezone.now)

    sender = models.ForeignKey('user.User')
    conversation = models.ForeignKey(
        Conversation,
        related_name="messages",
        on_delete=models.CASCADE
    )

    objects = MessageManager()

    class Meta:
        ordering = ['-create_date']

    def is_mine(self, user):
        if user.id == self.sender_id:
            return True
        return False

    def send_notification(self):
        NotificationSender.NewMessage(
            receivers=self.conversation.members.all().exclude(id=self.sender_id),
            message_text=self.text,
            message_create_date=self.create_date,
            sender=self.sender,
            conversation_id=self.conversation_id
        )

    @classmethod
    def create_first_message(cls, text, parent_id, teacher_id, sender,
                             file_uuid=None, create_date=None,
                             force_first_message=False, send_notification=True):
        message = cls(
            text=text,
            sender=sender,
        )
        if create_date:
            message.create_date = create_date

        if file_uuid:
            try:
                file = File.objects.get(uuid=file_uuid)
                message.file = file
            except File.DoesNotExist:
                raise exc.FileNotFoundException

        if Conversation.objects.filter(parent_id=parent_id, teacher_id=teacher_id).exists():
            if force_first_message:
                return
            conversation = Conversation.objects.get(parent_id=parent_id, teacher_id=teacher_id)
        else:
            conversation = Conversation(
                parent_id=parent_id,
                teacher_id=teacher_id
            )

        conversation.add_message(message)
        message.conversation = conversation
        message.save()

        if send_notification:
            message.send_notification()

        return message


class ConversationMembers(models.Model):
    conversation = models.ForeignKey(Conversation)
    user = models.ForeignKey('user.User')

    last_seen_date = models.DateTimeField(null=True)
    unread_count = models.PositiveSmallIntegerField(default=0)

    class Meta:
        db_table = 'conversation_conversation_members'
