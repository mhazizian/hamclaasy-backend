import random
from datetime import datetime, timedelta
from django.utils import timezone
from django.core.management.base import BaseCommand
from django.utils.crypto import get_random_string

from apps.badge.models import Badge
from apps.conversation.models import Message_old
from apps.file.models import File
from apps.file.public_files import class_images_male
from apps.klass.managers import ClassManager
from apps.klass.models import Class, ClassStudentMembership, ClassJoinMethod
from apps.post.models import Post
from apps.post.serializers import TeacherPostSerializer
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
    help = "Migrate Posts"

    def load_posts(self):
        data = requests.get("http://127.0.0.1:8000/migrate/post")
        data = data.json()

        for post_data in data:
            post = Post.objects.create(
                title=post_data['title'],
                description=post_data['description'],
                type=post_data['type'],
                writer=User.objects.get(id=post_data['writer_id']),
                files_uuid=[],
                create_date=get_time(post_data['create_date']),
                klass=Class.objects.get(id=post_data['klass_id']),
            )
            for file_uuid in post_data['files']:
                try:
                    file = File.objects.get(uuid=file_uuid)
                    post.files.add(file)
                except File.DoesNotExist:
                    print("- File not found: uuid={uuid}".format(uuid=file_uuid))

            post.save()



        print('- Load Posts Successful')

    def handle(self, *args, **options):
        self.load_posts()
