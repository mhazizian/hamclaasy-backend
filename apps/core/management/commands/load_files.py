import json
import random
import string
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
    help = "Migrate Files"

    def load_files(self):
        data = requests.get("http://127.0.0.1:8000/migrate/file")
        data = data.json()

        for file_data in data:
            # try:
            meta = file_data['meta']
            meta = meta.replace('\\u0000', '')
            nmeta = json.loads(meta)
            # except Exception as e:
            #     print("-File meta error uuid={uuid}".format(uuid=file_data['uuid']))
            #     print(e.message)
            #     nmeta = {}

            f = File(
                uuid=file_data['uuid'],
                link=file_data['link'],
                klass=Class.objects.get(id=file_data['klass_id']),
                creator=User.objects.get(id=file_data['owner_id']),
                create_date=get_time(file_data['create_date']),
                is_optimized=file_data['is_optimized'],
                filesize=int(file_data['filesize']),
                md5sum=file_data['md5sum'],
                meta=nmeta,
                orig_name=file_data['orig_name'],
            )
            f.save()

        print('- Load Files Successful')

    def handle(self, *args, **options):
        self.load_files()
