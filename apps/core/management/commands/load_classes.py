import random
from datetime import datetime, timedelta
from django.utils import timezone
from django.core.management.base import BaseCommand
from django.utils.crypto import get_random_string

from apps.badge.models import Badge
from apps.conversation.models import Message, MESSAGE_TYPE_CODES
from apps.file.models import File
from apps.file.public_files import class_images_male
from apps.klass.managers import ClassManager
from apps.klass.models import Class, ClassStudentMembership, ClassJoinMethod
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


def generate_invite_code():
    invite_code = gen_inv_code()

    while Class.objects.filter(invite_code=invite_code).exists():
        invite_code = gen_inv_code()
    return invite_code


def gen_inv_code():
    return get_random_string(
        length=5,
        allowed_chars='123456789QWERTYUPASDFGHJKLZXCVBNM',
    )


class Command(BaseCommand):
    help = "Migrate Messages"

    def load_classes(self):
        data = requests.get("http://127.0.0.1:8000/migrate/class")
        data = data.json()

        for klass_data in data:
            owner = User.objects.get(id=klass_data['teacher_id'])
            inv_code = generate_invite_code()

            uuid = random.choice([obj['uuid'] for obj in class_images_male])
            image = File.objects.get(uuid=uuid)

            klass = Class(
                id=klass_data['id'],
                title=klass_data['title'],
                description=klass_data['description'],
                school_name=klass_data['school_name'],
                create_date=get_time(klass_data['create_date']),
                owner=owner,
                gender=klass_data['gender'],
                invite_code=inv_code,
                image=image,
                grade='SE'
            )
            klass.save()
            Badge.init_klass(klass)

            for student_id in klass_data['students_id']:
                try:
                    student = User.objects.get(id=student_id)
                except:
                    continue

                if not student.is_student:
                    print("- Studnt not valid")
                    continue

                ClassStudentMembership.create(
                    student=student,
                    klass=klass,
                    join_method=ClassJoinMethod.BY_PARENT.value,
                    request_date=get_time(klass_data['create_date']),
                )

                Message.create_first_message(
                    text=klass.welcome_message,
                    parent_id=student._parent_id,
                    teacher_id=klass.owner_id,
                    sender=klass.owner,
                    force_first_message=True,
                    type_code=MESSAGE_TYPE_CODES['SYSTEM'],
                )

        print('- Load Classes Successful')

    def handle(self, *args, **options):
        self.load_classes()
