from django.core.management.base import BaseCommand
from django.db import transaction

from apps.conversation.models import Conversation, Message, ConversationMembers
from apps.user.models import User


def get_parent_classes(parent):
    parent_klasses = []
    for student in parent.childes.all():
        for klass in student.joined_classes.all():
            parent_klasses.append((klass, student))

    return parent_klasses


class Command(BaseCommand):
    help = "Update public data"

    def migrate_user_model(self):
        with transaction.atomic():
            for student in User.objects.all().exclude(_parent=None):
                if student._parent.gender == "M" and not student.father:
                    student.father = student._parent
                    # student._parent = None
                elif student._parent.gender == "F" and not student.mother:
                    student.mother = student._parent
                    # student._parent = None

                student.save()

        print("- Migrate User table Successful")

    def migrate_conversation_model(self):
        with transaction.atomic():
            Message.objects.filter(text=None).delete()
            Message.objects.filter(text='').delete()
            num = 1

            print('migrating conversations, number of conversations to be migrated: {}'.format(
                Conversation.objects.filter(klass=None).count()))

            for conversation in Conversation.objects.filter(klass=None):

                teacher_classes = conversation.teacher.owned_classes.all()
                parent_classes = get_parent_classes(conversation.parent)

                for klass, student in parent_classes:
                    if klass in teacher_classes:
                        new_conversation = Conversation.objects.create(
                            klass=klass,
                            student=student,
                            has_welcome_message=False,
                            add_default_members=False,
                        )

                        # add members to new conversation:
                        ConversationMembers.objects.create(
                            conversation=new_conversation,
                            user=klass.owner,
                            unread_count=conversation.teacher_unread_message_count,
                            last_seen_date=conversation.teacher_last_seen_date,
                            send_join_message_notification=False
                        )
                        if student.mother:
                            ConversationMembers.objects.create(
                                conversation=new_conversation,
                                user=student.mother,
                                unread_count=conversation.parent_unread_message_count,
                                last_seen_date=conversation.parent_last_seen_date,
                                send_join_message_notification=False
                            )

                        if student.father:
                            ConversationMembers.objects.create(
                                conversation=new_conversation,
                                user=student.father,
                                unread_count=conversation.parent_unread_message_count,
                                last_seen_date=conversation.parent_last_seen_date,
                                send_join_message_notification=False
                            )

                        for message in conversation.messages.all():
                            Message.objects.create(
                                conversation=new_conversation,
                                text=message.text,
                                sender=message.sender,
                                create_date=message.create_date,
                                send_notification=False,
                                announce_new_message=False
                            )

                if num % 100 == 0:
                    print('number of migrated conversation : {}'.format(num))
                num += 1

        print("- Migrate Conversation and Message table Successful")

    def handle(self, *args, **options):
        self.migrate_user_model()
        self.migrate_conversation_model()
