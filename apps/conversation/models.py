from django.contrib.postgres.fields import JSONField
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

    def create(self, sender, conversation, text=None, file_uuid=None, send_notification=True, **extra_fields):
        if ((not text) or text == '') and (not file_uuid):
            raise exc.CreateMessageNoDataException

        message = self.model(
            text=text,
            conversation=conversation,
            sender=sender,
            **extra_fields,
        )
        if file_uuid:
            try:
                file = File.objects.get(uuid=file_uuid)
                message.file = file
            except File.DoesNotExist:
                raise exc.FileNotFoundException

        message.save(using=self._db)
        conversation.add_message(message=message)

        if send_notification:
            message.send_notification()

        return message


class Conversation(models.Model):
    teacher = models.ForeignKey(User, related_name='conversations_as_teacher')
    parent = models.ForeignKey(User, related_name='conversations_as_parent')

    last_message = JSONField(null=True)
    last_message_time = models.DateTimeField(null=True)

    teacher_last_seen_date = models.DateTimeField(null=True)
    parent_last_seen_date = models.DateTimeField(null=True)

    teacher_unread_message_count = models.IntegerField(default=0)
    parent_unread_message_count = models.IntegerField(default=0)

    class Meta:
        unique_together = ("teacher", "parent")

    def unread_count(self, user):
        if user.id == self.teacher_id:
            return self.teacher_unread_message_count
        if user.id == self.parent_id:
            return self.parent_unread_message_count

        raise exc.UserNotInConversationException

    def add_message(self, message):
        self.last_message = {
            'text': message.text,
            'sender_id': message.sender_id,
            'file_data': message.file_data
        }
        self.last_message_time = message.create_date

        if message.sender_id == self.teacher_id:
            self.teacher_unread_message_count = 0
            self.parent_unread_message_count += 1

            self.parent.new_parent_message_count += 1
            self.parent.save()

            self.teacher_last_seen_date = message.create_date
        else:
            self.parent_unread_message_count = 0
            self.teacher_unread_message_count += 1

            self.teacher.new_teacher_message_count += 1
            self.teacher.save()

            self.parent_last_seen_date = message.create_date

        self.save()

    def update_last_seen(self, user):
        if user.id != self.teacher_id and user.id != self.parent_id:
            raise exc.UserNotInConversationException

        if user.id == self.teacher_id:
            self.teacher_last_seen_date = timezone.now()

            self.teacher.new_teacher_message_count -= self.teacher_unread_message_count
            self.teacher.save()

            self.teacher_unread_message_count = 0

        if user.id == self.parent_id:
            self.parent_last_seen_date = timezone.now()

            self.parent.new_parent_message_count -= self.parent_unread_message_count
            self.parent.save()

            self.parent_unread_message_count = 0
        self.save()

    def __str__(self):
        return 'conv_members: ({teacher_id}, {parent_id})'.format(
            conversation_id=self.id,
            teacher_id=self.teacher_id,
            parent_id=self.parent_id)

    @classmethod
    def send_group_messages(cls, teacher, parents_id, text, file_uuid=None):
        for parent_id in parents_id:
            try:
                conversation = cls.objects.get(parent_id=int(parent_id), teacher_id=teacher.id)

                Message.objects.create(
                    sender=teacher,
                    conversation=conversation,
                    text=text,
                    file_uuid=file_uuid,
                )
            except Conversation.DoesNotExist:
                pass
            except ValueError:
                raise exc.ParametersIsNotValidException


class Message(models.Model):
    text = models.CharField(max_length=1000, null=True, default=None)
    create_date = models.DateTimeField(default=timezone.now)

    sender = models.ForeignKey(User)
    conversation = models.ForeignKey(
        Conversation,
        related_name="messages",
        on_delete=models.CASCADE
    )
    file = models.ForeignKey(File, null=True, default=None)

    objects = MessageManager()

    @property
    def file_data(self):
        if self.file:
            return {
                'uuid': self.file.uuid,
                'link': self.file.link,
                'orig_name': self.file.orig_name,
                'meta': self.file.meta,
            }
        return None

    def is_mine(self, user):
        if user.id == self.sender_id:
            return True
        return False

    def send_notification(self):
        audience = self.conversation.teacher
        if self.conversation.teacher_id == self.sender_id:
            audience = self.conversation.parent

        if self.conversation.teacher_id == self.conversation.parent_id:
            return

        NotificationSender.NewMessage(
            receiver_id=audience.id,
            message_text=self.text,
            message_file=self.file,
            message_create_date=self.create_date,
            sender=self.sender,
            conversation_id=self.conversation_id
        )

        # notification.send_message_to_user(
        #     user_id=audience.id,
        #     title="پیام جدید از {}".format(str(self.sender)),
        #     body=self.text,
        #     data={
        #         "key": "NewMessage",
        #         "text": self.text,
        #         "sender": {
        #             "id": self.sender_id,
        #             "first_name": self.sender.first_name,
        #             "last_name": self.sender.last_name,
        #             "link": self.sender.image_link
        #         },
        #         "file": file_data,
        #         "conversation_id": self.conversation_id,
        #     }
        # )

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
