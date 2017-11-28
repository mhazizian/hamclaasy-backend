# -*- coding: utf-8 -*-
from __future__ import unicode_literals

import hashlib
import time
import binascii

from django.conf import settings
from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin
from django.contrib.auth.validators import UnicodeUsernameValidator
from django.core import validators
from django.db import models
from django.utils import timezone
from django.utils.translation import ugettext_lazy as _

from .managers import UserManager

GENDER_CHOICES = (
    ('M', 'Male'),
    ('F', 'Female'),
)


# def hash_password(created_date, password):
#     salt = settings.PUB_SALT + str(time.mktime(created_date.timetuple()))[:-2]
#     res = hashlib.pbkdf2_hmac('sha256', password, salt, 100000)
#     return binascii.hexlify(res)


# from django.contrib.auth.hashers import PBKDF2PasswordHasher
#
#
# class MyPBKDF2PasswordHasher(PBKDF2PasswordHasher):
#     iterations = 100000
#
#     def __init__(self, created_date):
#         self.created_date = created_date
#
#     def salt(self):
#         return settings.PUB_SALT + str(time.mktime(self.created_date.timetuple()))[:-2]


class User(PermissionsMixin, AbstractBaseUser):
    username_validator = UnicodeUsernameValidator()

    username = models.CharField(
        _('username'),
        max_length=150,
        unique=True,
        help_text=_('Required. 150 characters or fewer. Letters, digits and @/./+/-/_ only.'),
        validators=[username_validator],
        error_messages={
            'unique': _("A user with that username already exists."),
        },
    )
    gender = models.CharField(max_length=1, choices=GENDER_CHOICES, null=True)
    email = models.EmailField(_('email address'), blank=True, null=True)
    phone_number = models.CharField(
        _('phone number'),
        unique=True,
        db_index=True,
        max_length=12,
        validators=[validators.MinLengthValidator(12)],
        null=True)
    first_name = models.CharField(_('first name'), max_length=60, null=True, blank=True)
    last_name = models.CharField(_('last name'), max_length=60, null=True, blank=True)
    is_staff = models.BooleanField(
        'staff status',
        default=False,
        help_text='Designates whether the user can log into this admin site.',
    )
    is_active = models.BooleanField(
        'active',
        default=True,
        help_text=_(
            'Designates whether this user should be treated as active. '
            'Unselect this instead of deleting accounts.'
        ),
    )
    create_date = models.DateTimeField(_('create date'))

    objects = UserManager()

    EMAIL_FIELD = 'email'
    USERNAME_FIELD = 'username'
    REQUIRED_FIELDS = []

    class Meta:
        db_table = 'user'
        verbose_name = 'کاربر'
        verbose_name_plural = 'کاربران'

    def get_full_name(self):
        return self.fullname

    def get_short_name(self):
        return self.fullname

    # @classmethod
    # def create(cls, username, password, phone_number, email=None,
    #            first_name=None, last_name=None):
    #     now = timezone.now()
    #     user = cls(
    #         username=username,
    #         password=hash_password(now, password),
    #         create_date=now,
    #         phone_number=phone_number,
    #         first_name=first_name,
    #         last_name=last_name,
    #         email=email,
    #     )
    #     user.save()
    #     return user
