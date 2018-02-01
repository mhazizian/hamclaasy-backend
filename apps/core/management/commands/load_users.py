from datetime import datetime, timedelta
from pytz import timezone

import requests
from django.core.management.base import BaseCommand

from apps.user.managers import UserManager
from apps.user.models import User


def get_time(time_stamp):
    if time_stamp is None:
        return None
    time_stamp = int(time_stamp)

    # tz = timezone('Asia/Tehran')
    delta = timedelta(hours=3, minutes=30)
    d = datetime.fromtimestamp(time_stamp, tz=timezone('UTC'))
    res = d + delta
    return res


def add_student(user):
    if user['parent']:
        child = User(
            id=user['id'],
            username=None,
            first_name=user['first_name'],
            last_name=user['last_name'],
            gender=user['gender'],
            mobile=None,
            _parent_id=int(user['parent']),
            image=None,
            # image=UserManager.get_rnd_image(user['gender']),
            is_student=True,
            create_date=get_time(user['create_date']),
            has_new_password=user['has_new_password']
        )
        child.save()


def add_teacher_or_parent(user):
    user = User(
        id=user['id'],
        username=user['username'],
        password=user['password'],
        first_name=user['first_name'],
        last_name=user['last_name'],
        gender=user['gender'],
        mobile=user['phone_number'],
        _parent_id=None,
        image=None,
        # image=UserManager.get_rnd_image(user['gender']),
        is_student=False,
        is_teacher=user['is_teacher'],
        is_parent=user['is_parent'],
        create_date=get_time(user['create_date']),
        last_login=get_time(user['last_login']),
    )
    user.save()


class Command(BaseCommand):
    help = "Migrate Users"

    def load_users(self):
        data = requests.get("http://127.0.0.1:8000/migrate/user")
        data = data.json()

        for user in data:
            if not user['is_student']:
                add_teacher_or_parent(user)

        for user in data:
            if user['is_student']:
                add_student(user)

        for user in User.objects.all():
            if user.mobile and user.mobile != "" and user.mobile != " ":
                user.username = user.mobile
                user.save()

        print('- Load Users Successful')

    def handle(self, *args, **options):
        self.load_users()
