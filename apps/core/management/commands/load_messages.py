from datetime import datetime, timedelta
from django.utils import timezone
from django.core.management.base import BaseCommand

from apps.conversation.models import Message, Conversation
from apps.user.models import User
import requests
import pytz


def get_time(time_stamp):
    if time_stamp is None:
        return None
    time_stamp = int(time_stamp)

    # tz = timezone('Asia/Tehran')
    delta = timedelta(hours=3, minutes=30)
    d = datetime.fromtimestamp(time_stamp, tz=pytz.timezone('UTC'))
    res = d + delta
    return res


class Command(BaseCommand):
    help = "Migrate Messages"

    def load_messages(self):
        data = requests.get("http://127.0.0.1:8000/migrate/conversation")
        data = data.json()

        for message in data:
            sender = User.objects.get(id=message['sender_id'])

            # teacher = User.objects.get(id=message['teacher_id'])
            # parent = User.objects.get(id=message['parent_id'])
            #
            # if (not teacher.is_teacher) or (not parent.is_parent):
            #     print("- Conversation members roll, doesn't match")
            #     continue

            Message.create_first_message(
                parent_id=message['parent_id'],
                teacher_id=message['teacher_id'],
                sender=sender,
                text=message['text'],
                create_date=get_time(message['create_date']),
                type_code=message['type_code'],
            )

        for conversation in Conversation.objects.all():
            conversation.parent_unread_message_count = 0
            conversation.teacher_unread_message_count = 0

            conversation.parent_last_seen_date = timezone.now()
            conversation.teacher_last_seen_date = timezone.now()

            conversation.save()

        print('- Load Messages Successful')

    def handle(self, *args, **options):
        self.load_messages()
