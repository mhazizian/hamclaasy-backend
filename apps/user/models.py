from datetime import timedelta
from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin
from django.contrib.auth.validators import UnicodeUsernameValidator
from django.core import validators
from django.db import models
from django.utils import timezone
from django.utils.translation import ugettext_lazy as _

from .managers import UserManager, AuthSmsManager
from utils.sms import send_validate_code
from utils import exc

GENDER_CHOICES = (
    ('M', 'Male'),
    ('F', 'Female'),
)
TEACHER_KEYWORD = "teacher"
PARENT_KEYWORD = "parent"
STUDENT_KEYWORD = "student"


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
    email = models.EmailField(blank=True, null=True)
    mobile = models.CharField(
        unique=True,
        db_index=True,
        max_length=12,
        validators=[validators.MinLengthValidator(12)],
        null=True)
    first_name = models.CharField(max_length=60, null=True, blank=True)
    last_name = models.CharField(max_length=60, null=True, blank=True)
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

    _parent = models.ForeignKey(
        "User",
        related_name="childes",
        blank=True,
        null=True,
    )

    is_teacher = models.BooleanField(default=False)
    is_parent = models.BooleanField(default=False)
    is_student = models.BooleanField(default=False)

    objects = UserManager()

    EMAIL_FIELD = 'email'
    USERNAME_FIELD = 'username'
    REQUIRED_FIELDS = []

    def get_full_name(self):
        full_name = '%s %s' % (self.first_name, self.last_name)
        return full_name.strip()

    def get_short_name(self):
        return self.username

    @property
    def parent(self):
        if self.is_student:
            return self._parent
        raise exc.UserShouldBeStudentException(False)

    @property
    def roles(self):
        res = []
        if self.is_teacher:
            res.append(TEACHER_KEYWORD)
        if self.is_parent:
            res.append(PARENT_KEYWORD)
        if self.is_student:
            res.append(STUDENT_KEYWORD)

        return res

    @classmethod
    def already_registered(cls, mobile):
        return cls.objects.filter(mobile=mobile).exists()

    @classmethod
    def signup(cls, mobile, password, first_name=None, last_name=None,
               gender=None, is_teacher=False, is_parent=False):
        return cls.objects.create_user(
            username=mobile,
            mobile=mobile,
            password=password,
            first_name=first_name,
            last_name=last_name,
            gender=gender,
            is_teacher=is_teacher,
            is_parent=is_parent
        )


class AuthSms(models.Model):
    mobile = models.CharField(
        max_length=12,
        primary_key=True
    )
    sent_date = models.DateTimeField(
        _('last sent sms time'),
        default=timezone.now
    )

    code = models.CharField(_('security code'), max_length=6)
    is_registered = models.BooleanField(default=False)

    objects = AuthSmsManager()

    class Meta:
        db_table = 'user_auth_sms'
        verbose_name = 'Auth SMS'
        verbose_name_plural = 'Auth SMSs'

    def trigger(self):
        """
        In case last sms were sent in less than 30 sec ago,
            no action will be taken
        In case last sms were sent in less than 10 mins ago,
            the validation code will not change.

        else we will have new validation code.
        """
        now = timezone.now()
        if now - self.sent_date < timedelta(seconds=30):
            return
        if now - self.sent_date > timedelta(seconds=600):
            self._re_init()

        self._send_sms(set_sent_date=True)

    def _re_init(self):
        self.code = AuthSmsManager.get_validation_code()

    def _send_sms(self, set_sent_date=True):
        send_validate_code(
            self.mobile,
            self.code
        )
        if set_sent_date:
            self.sent_date = timezone.now()
            self.save()
