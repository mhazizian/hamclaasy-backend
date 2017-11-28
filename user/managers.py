import hashlib

import binascii

import time
from django.contrib.auth.base_user import BaseUserManager
from django.contrib.auth.hashers import make_password
from django.utils import timezone

from hamclassy import settings
from utils.error_codes import ErrorCode
from utils.exceptions import AppError


def represents_int(s):
    try:
        int(s)
        return True
    except ValueError:
        return False


def hash_password(created_date, password):
    salt = settings.PUB_SALT + str(time.mktime(created_date.timetuple()))[:-2]
    res = hashlib.pbkdf2_hmac('sha256', password.encode(), salt.encode(), 100000)
    return binascii.hexlify(res)


class UserManager(BaseUserManager):
    use_in_migrations = True

    @classmethod
    def normalize_phone_number(cls, phone_number):
        """
        Normalize the phone_number number.
        """
        if not represents_int(phone_number):
            raise AppError(ErrorCode.PhoneNumber.invalid_number)

        if len(phone_number) == 11 and phone_number[0] == '0':
            phone_number = '98' + phone_number[1:]
        if len(phone_number) == 10 and phone_number[0] == '9':
            phone_number = '98' + phone_number[:]
        if len(phone_number) != 12 or (not phone_number[:2] == '98'):
            raise AppError(ErrorCode.PhoneNumber.invalid_number)
        return phone_number

    def _create_user(self, username, password, email=None, phone_number=None, **extra_fields):
        """
        Creates and saves a User with the given email and password.
        """
        if email:
            email = self.normalize_email(email)
        if phone_number:
            phone_number = self.normalize_phone_number(phone_number)
        username = self.model.normalize_username(username)

        now = timezone.now()
        user = self.model(username=username,
                          password=hash_password(now, password),
                          email=email,
                          phone_number=phone_number,
                          create_date=now,
                          **extra_fields)
        # user.set_password(password)
        user.save(using=self._db)
        return user

    def create_user(self, username, password=None, email=None, phone_number=None, **extra_fields):
        extra_fields.setdefault('is_staff', False)
        extra_fields.setdefault('is_superuser', False)
        extra_fields.setdefault('is_active', False)

        return self._create_user(username, password, email, phone_number, **extra_fields)

    def create_superuser(self, username, password, email=None, phone_number=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('is_active', True)
        # email = input('email: ')

        if extra_fields.get('is_staff') is not True:
            raise ValueError('Superuser must have is_staff=True.')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('Superuser must have is_superuser=True.')

        return self._create_user(username, password, email, phone_number, **extra_fields)
