import hashlib
import binascii
import random
import time

import re
from django.db import models
from django.conf import settings
from django.contrib.auth.base_user import BaseUserManager
from django.utils import timezone

from apps.file.models import File
from apps.file import public_files
from apps.file.public_files import user_banner_category
from apps.user.signals import new_user
from utils import exc
from utils.common import normalize_mobile


def hash_password(created_date, password):
    salt = settings.PUB_SALT + str(time.mktime(created_date.timetuple()))[:-2]
    res = hashlib.pbkdf2_hmac('sha256', password.encode(), salt.encode(), 100000)
    return binascii.hexlify(res).decode('utf-8')


def normalize_email(email):
    """
    Normalize the email address by lowercasing the domain part of it.
    """
    if not email:
        return None

    try:
        email_name, domain_part = email.strip().rsplit('@', 1)
    except ValueError:
        raise exc.EmailInvalidException(False)
    else:
        email = '@'.join([email_name, domain_part.lower()])

    if not re.match(r"[^@]+@[^@]+\.[^@]+", email):
        raise exc.EmailInvalidException(False)
    return email


class UserManager(BaseUserManager):
    use_in_migrations = True

    def _create_user(self, username, password, mobile=None, email=None, image=None, banner=None, **extra_fields):
        """
        Creates and saves a User with the given password, mobile and email.
        """
        if not (username is None):
            username = self.model.normalize_username(username)

        if mobile:
            mobile = normalize_mobile(mobile)
        if email:
            email = normalize_email(email)
        if not image:
            image = self.get_rnd_image(
                extra_fields.get('gender', "F"),
                is_student=extra_fields.get('is_student', False)
            )
        if extra_fields.get('is_student', False) and not banner:
            banner_uuid = random.choice(user_banner_category['student'][extra_fields.get('gender', "M")])['uuid']
            banner = File.get_by_uuid(banner_uuid)

        now = timezone.now()
        user = self.model(username=username,
                          password=hash_password(now, password),
                          mobile=mobile,
                          email=email,
                          create_date=now,
                          last_login=now,
                          image=image,
                          banner=banner,
                          **extra_fields)
        user.save(using=self._db)
        new_user.send(sender=self.__class__, user=user, is_created=True)

        from apps.user.models import UserInvitations
        if UserInvitations.objects.filter(invited_mobile=user.mobile).exists():
            UserInvitations.objects.get(invited_mobile=user.mobile).apply_score()

        return user

    def create_user(self, username, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', False)
        extra_fields.setdefault('is_superuser', False)
        extra_fields.setdefault('is_active', False)

        return self._create_user(username, password, **extra_fields)

    def create_superuser(self, username, password, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('is_active', True)
        mobile = input('Mobile: ')
        email = input('Email: ')

        if extra_fields.get('is_staff') is not True:
            raise ValueError('Superuser must have is_staff=True.')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('Superuser must have is_superuser=True.')

        return self._create_user(username, password, mobile, email, **extra_fields)

    @staticmethod
    def get_rnd_image(gender, is_student=False):
        if gender == 'M':
            if is_student:
                user_avatars = public_files.student_avatars_male
            else:
                user_avatars = public_files.teacher_or_parents_avatars_male
        else:
            if is_student:
                user_avatars = public_files.student_avatars_female
            else:
                user_avatars = public_files.teacher_or_parents_avatars_female

        uuid = random.choice([obj['uuid'] for obj in user_avatars])
        return File.objects.get(uuid=uuid)


class AuthSmsManager(models.Manager):
    use_in_migrations = True

    @classmethod
    def get_validation_code(cls):
        """
        return 5 digits random number
        """
        return str(random.randint(10000, 99999))

    def _create_mobile(self, mobile, send_sms=False, **extra_fields):
        """
        Creates and saves a PhoneNumber with the given mobile.
        in case send_sms=True, also send activation code to given mobile
        """
        mobile = normalize_mobile(mobile)

        phone = self.model(
            mobile=mobile,
            code=self.get_validation_code(),
            **extra_fields,
        )
        phone.save(using=self._db)
        if send_sms:
            phone._send_sms(set_sent_date=True)
        return phone

    def create(self, mobile, send_sms=False, **extra_fields):
        return self._create_mobile(mobile, send_sms, **extra_fields)
