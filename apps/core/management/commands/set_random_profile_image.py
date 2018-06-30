from datetime import datetime, timedelta
from pytz import timezone

import requests
from django.core.management.base import BaseCommand

from apps.user.managers import UserManager
from apps.user.models import User


class Command(BaseCommand):
    help = "Set profile image"

    def set_profile_image(self):
        for user in User.objects.all():
            if user.is_student:
                image = UserManager.get_rnd_image(user.gender, True)
                user.image = image
                user.save()
                continue

            image = UserManager.get_rnd_image(user.gender, False)
            user.image = image
            user.save()

        print('- Set Profile picture Successful')

    def handle(self, *args, **options):
        self.set_profile_image()
