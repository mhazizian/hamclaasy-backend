from django.contrib.postgres.fields import JSONField
from django.utils import timezone
from django.db import models

from apps.conversation.tasks import announce_new_message_to_members, see_conversation
from apps.file.models import File
from apps.notification.sender import NotificationSender
from apps.user.models import User
from utils import exc

MESSAGE_TYPE_CODES_CHOICES = (
    (0, 'SYSTEM'),
    (1, 'TEXT'),
    (2, 'VOICE'),
    (3, 'AUDIO'),
    (4, 'IMAGE'),
    (5, 'VIDEO'),
    (6, 'OTHERS'),
)

MESSAGE_TYPE_CODES = {
    the_type: code for code, the_type in MESSAGE_TYPE_CODES_CHOICES
}

AUDIO_TYPES = ('audio/mpeg',)
IMAGE_TYPES = ('image/jpeg', 'image/png', 'image/bmp', 'image/gif')
VIDEO_TYPES = ('video/mp4',)


def get_empty_dic():
    return {}


class MessageManager(models.Manager):
    use_in_migrations = False

    def create(self, sender, conversation, text=None, send_notification=True, announce_new_message=True, file_uuid=None,
               type_code=MESSAGE_TYPE_CODES['TEXT'], **extra_fields):
        if (((not text) or text == '') and (file_uuid == None)):
            raise exc.CreateMessageNoDataException

        message = self.model(
            text=text,
            conversation=conversation,
            sender=sender,
            type_code=type_code,
            **extra_fields,
        )

        if file_uuid:
            try:
                file = File.get_by_uuid(uuid=file_uuid)
                message.file = file
            except File.DoesNotExist:
                raise exc.FileNotFoundException

        message.save(using=self._db)
        conversation.add_message(message=message)

        if send_notification:
            message.send_notification()

        if sender and announce_new_message:
            announce_new_message_to_members(conversation_id=conversation.id, sender_id=sender.id)

        return message


class ConversationManager(models.Manager):
    use_in_migrations = False

    def create(self, student, klass, has_welcome_message=True, add_default_members=True, **extra_fields):
        conversation = self.model(
            student=student,
            klass=klass,
            **extra_fields,
        )
        conversation.save(using=self._db)

        # Add default members to conversation:
        if add_default_members:
            ConversationMembers.objects.create(conversation=conversation, user=klass.owner,
                                               send_join_message_notification=False)
            # ConversationMembers.objects.create(conversation=conversation, user=student, create_join_message=False)

            from apps.klass.models import ClassCoTeacherMembership

            co_teacher_memberships = ClassCoTeacherMembership.objects.filter(klass_id=klass.id)
            for membership in co_teacher_memberships:
                if membership.conversation_access_permission:
                    ConversationMembers.objects.create(
                        conversation=conversation,
                        user=membership.co_teacher,
                        send_join_message_notification=False
                    )
                    Message.objects.create(
                        conversation=conversation,
                        text=conversation.get_join_message_text(membership.co_teacher),
                        sender=None,
                        is_system_message=True,
                        send_notification=True,
                        type_code=MESSAGE_TYPE_CODES['SYSTEM'],
                    )

            if student.mother:
                ConversationMembers.objects.create(conversation=conversation, user=student.mother,
                                                   send_join_message_notification=(not klass.is_test_class))
            if student.father:
                ConversationMembers.objects.create(conversation=conversation, user=student.father,
                                                   send_join_message_notification=(not klass.is_test_class))

        # Create Welcome message:
        if has_welcome_message:
            Message.objects.create(
                conversation=conversation,
                text=klass.welcome_message,
                sender=klass.owner,
                send_notification=False,
                type_code=MESSAGE_TYPE_CODES['SYSTEM'],
            )

        return conversation

    def delete_klass_co_teacher_conversation(self, co_teacher, klass):
        for conversation in Conversation.objects.filter(klass=klass):
            member = ConversationMembers.objects.filter(conversation=conversation, user=co_teacher)
            member.delete()

            Message.objects.create(
                conversation=conversation,
                text=conversation.get_leave_message_text(co_teacher),
                sender=None,
                is_system_message=True,
                send_notification=True,
                type_code=MESSAGE_TYPE_CODES['SYSTEM']
            )


class ConversationMembersManager(models.Manager):
    use_in_migrations = False

    def create(self, conversation, user, send_join_message_notification=True, **extra_fields):
        if self.filter(conversation=conversation, user=user).exists():
            return

        Message.objects.create(
            conversation=conversation,
            text=conversation.get_join_message_text(user),
            sender=None,
            is_system_message=True,
            send_notification=send_join_message_notification,
            type_code=MESSAGE_TYPE_CODES['SYSTEM']
        )

        conversation_membership = self.model(
            conversation=conversation,
            user=user,
            **extra_fields,
        )
        conversation_membership.save(using=self._db)

        return conversation_membership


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

    mother_last_seen_date = models.DateTimeField(null=True)
    father_last_seen_date = models.DateTimeField(null=True)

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
        # from .serializers import MessageSerializer
        # self.last_message = MessageSerializer(instance=message).data
        self.last_message = {
            'id': self.id,
            'text': message.text,
            'sender_id': message.sender_id,
            'is_system_message': message.is_system_message,
            'is_deleted': message.is_deleted,
            'file_data': message.file_data,
            'type': message.type_code,
        }
        self.last_message_time = message.create_date
        self.save()

    def update_last_seen(self, user):
        see_conversation.delay(conversation_id=self.id, user_id=user.id)

    def get_join_message_text(self, user):
        if user.id == self.student.mother_id:
            return "مادر {student_name} به روزنگار کلاس {klass_caption} پیوست".format(
                klass_caption=self.klass.caption,
                student_name=self.student.get_full_name()
            )
        if user.id == self.student.father_id:
            return "پدر {student_name} به روزنگار کلاس {klass_caption} پیوست".format(
                klass_caption=self.klass.caption,
                student_name=self.student.get_full_name()
            )
        if user.gender == 'M':
            return "آقای {user} به روزنگار کلاس {klass_caption} پیوست".format(
                klass_caption=self.klass.caption,
                user=user.get_full_name()
            )
        return "خانم {user} به روزنگار کلاس {klass_caption} پیوست".format(
            klass_caption=self.klass.caption,
            user=user.get_full_name()
        )

    def get_leave_message_text(self, user):
        if user.gender == 'M':
            return "آقای {user} از روزنگار رفت".format(
                user=user.get_full_name()
            )
        return "خانم {user} از روزنگار رفت".format(
            user=user.get_full_name()
        )

    def __str__(self):
        return 'conv_detail: (klass_id: {klass_id}, student: {student_id})'.format(
            conversation_id=self.id,
            klass_id=self.klass_id,
            student_id=self.student_id
        )

    def get_notification_title_for_parents(self):
        return "پیام جدید از کلاس {}".format(self.klass.caption)

    def get_notification_title_for_system_message(self):
        return "پیام جدید از کلاس {}".format(self.klass.caption)

    def get_notification_title_for_teachers(self, sender_id):
        if sender_id == self.student.mother_id:
            return "پیام جدید از مادر {}".format(str(self.student))
        else:
            return "پیام جدید از پدر {}".format(str(self.student))

    @classmethod
    def send_group_messages(cls, sender, klass_id, students_id, text, type_code, send_notification=False, ):
        for student_id in students_id:
            try:
                conversation = cls.objects.get(klass_id=klass_id, student_id=int(student_id))

                Message.objects.create(
                    sender=sender,
                    conversation=conversation,
                    text=text,
                    send_notification=send_notification,
                    type_code=type_code,
                )
            except Conversation.DoesNotExist:
                pass
            except ValueError:
                raise exc.ParametersIsNotValidException

    def unread_messages(self, user):
        try:
            participant_detail = ConversationMembers.objects.get(conversation=self, user=user)
        except ConversationMembers.DoesNotExist:
            raise exc.UserNotInConversationException
        participant_last_seen = participant_detail.last_seen_date
        unread_messages = Message.objects.filter(conversation=self, create_date__gt=participant_last_seen)
        return unread_messages


class Message(models.Model):
    text = models.CharField(max_length=1000, null=True, default=None, blank=True)
    create_date = models.DateTimeField(default=timezone.now)

    type_code = models.PositiveSmallIntegerField(null=True)

    sender = models.ForeignKey(
        'user.User',
        null=True,
        on_delete=models.SET_NULL,
        related_query_name='message',
    )
    conversation = models.ForeignKey(
        Conversation,
        related_name="messages",
        on_delete=models.CASCADE
    )
    is_system_message = models.BooleanField(default=False)
    is_deleted = models.BooleanField(default=False)

    file = models.ForeignKey(File, null=True, default=None, on_delete=models.SET_NULL, )

    objects = MessageManager()

    class Meta:
        ordering = ['-create_date']

    def is_mine(self, user):
        if user.id == self.sender_id:
            return True
        return False

    def mark_as_deleted(self):
        # TODO : decide whether delete message text and data or not?!
        # self.text = ""
        self.is_deleted = True
        self.save()

        self.conversation.last_message['is_deleted'] = True
        self.conversation.save()

    def send_notification(self):
        student_parents_id = self.conversation.student.get_parents_id()
        teacher_receivers = self.conversation.members.all().exclude(id__in=student_parents_id)
        parent_receivers = self.conversation.members.filter(id__in=student_parents_id)

        if self.sender:
            teacher_receivers = teacher_receivers.exclude(id=self.sender_id)
            parent_receivers = parent_receivers.exclude(id=self.sender_id)

        NotificationSender.NewMessage(
            parent_receivers=parent_receivers,
            teacher_receivers=teacher_receivers,
            message=self,
            conversation=self.conversation,
        )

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

    @classmethod
    def create_first_message(cls, text, parent_id, teacher_id, sender,
                             file_uuid=None, create_date=None,
                             force_first_message=False, send_notification=True, type_code=1):
        message = cls(
            text=text,
            sender=sender,
            type_code=type_code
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
    conversation = models.ForeignKey(Conversation, on_delete=models.CASCADE)
    user = models.ForeignKey('user.User', on_delete=models.CASCADE)

    last_seen_date = models.DateTimeField(null=True)
    unread_count = models.PositiveSmallIntegerField(default=0)

    objects = ConversationMembersManager()

    class Meta:
        db_table = 'conversation_conversation_members'

    @classmethod
    def calculate_teacher_unread_count(cls, teacher, klass):
        conversation_members = cls.objects.filter(user=teacher, conversation__klass=klass).distinct()
        unread_count = 0
        for conversation_member in conversation_members:
            unread_count += conversation_member.unread_count
        return unread_count

    @classmethod
    def calculate_parent_unread_count(cls, parent, child):
        conversation_members = cls.objects.filter(user=parent, conversation__student=child).distinct()
        unread_count = 0
        for conversation_member in conversation_members:
            unread_count += conversation_member.unread_count
        return unread_count
