import logging
import random

from django.conf import settings
from django.db import models
from django.utils import timezone
from django.core import validators

from apps.core.models import BanAccessToModel
from utils import exc
from utils.common import get_random_5_digit
from utils.exc import AppException
from utils.sms import send_signup_sms
from requests import ConnectionError as RequestConnectionError
logger = logging.getLogger('sms_service')


class BaseVerificationCode(BanAccessToModel):
    """Base Verification Code"""

    code_range = (10000, 99999)
    expiry_duration = timezone.timedelta(seconds=settings.ACTIVATION_CODE_EXPIRATION_INTERVAL_SECONDS)
    min_regeneration_interval = timezone.timedelta(
        seconds=settings.ACTIVATION_CODE_MIN_REGENERATION_INTERVAL_SECONDS)
    limit_number = 100
    code_length = 5
    sms_message = '{}'

    identity = models.CharField(max_length=254, unique=True)
    create_date = models.DateTimeField(default=timezone.now)
    last_generated_date = models.DateTimeField(default=timezone.now)
    _code = models.PositiveIntegerField(
        validators=[
            validators.MinValueValidator(10000),
            validators.MaxValueValidator(99999)
        ],
        default=get_random_5_digit, )
    produced_count = models.PositiveIntegerField(default=1)
    is_used = models.BooleanField(default=False)

    class Meta:
        abstract = True

    @property
    def code(self):
        return self._code

    @code.setter
    def code(self, value):
        self.produced_count += 1
        self._code = value

    def __str__(self):
        return self.identity + ', ' + str(self.last_generated_date)

    def generate_code(self):
        return random.randint(*self.code_range)

    def is_expired(self):
        return self.last_generated_date < timezone.now() - self.expiry_duration

    def check_reached_limitation_number(self):
        return self.produced_count >= self.limit_number

    def check_reached_limitation_time(self):
        return self.last_generated_date > timezone.now() - self.min_regeneration_interval

    def has_regenerate_permission(self):
        return (
                not self.check_reached_limitation_number() and
                not self.check_reached_limitation_time()
        )

    def regenerate(self):
        if self.is_expired() or self.is_used:
            self.code = self.generate_code()
            self.last_generated_date = timezone.now()

        self.is_used = False
        self.save()

    def get_expiration_date_time(self):
        return self.last_generated_date + self.expiry_duration

    def send_via_sms(self):
        try:
            send_signup_sms(self.identity, self.code)
        except (RequestConnectionError, exc.SmsServerNotRespondingException) as e:
            logger.error(
                e.message,
                exc_info=True
            )

            raise exc.SmsServerNotRespondingException

    def is_valid(self, code, raise_exception=True):
        if self.is_expired():
            raise exc.VerificationCodeIsExpiredException

        if str(self.code) != str(code):
            if raise_exception:
                raise exc.VerificationCodeIsNotValidException
            return False

        if self.is_used:
            if raise_exception:
                raise exc.VerificationCodeAlreadyUsedException
            return False

        return True

    @classmethod
    def get_valid_code(cls, identity, code, raise_exception=True):
        try:
            code = int(code)
        except ValueError:
            raise exc.InvalidActivationCode

        try:
            verification_code = cls.objects.get(identity=identity, _code=code)
        except cls.DoesNotExist:
            if raise_exception:
                raise exc.VerificationCodeIsNotValidException
            return False

        if not verification_code.has_access(raise_exception=raise_exception):
            return False

        try:
            if verification_code.is_valid(code=code, raise_exception=raise_exception):
                verification_code.access_approved()
                return verification_code

        except AppException as exception:
            verification_code.access_denied()
            raise exception

        verification_code.access_denied()
        return False


class ActivationCode(BaseVerificationCode):
    """ActivationCode for user registration"""
    sms_message = 'لطفا جهت ورود به «هم‌كلاسي» از كد {} استفاده نماييد.'

    class Meta(BaseVerificationCode.Meta):
        db_table = 'user_activation_code'


class MobileResetCode(BaseVerificationCode):
    """MobileResetCode for user mobile rest """
    sms_message = 'کد جدید شما: {}'

    class Meta(BaseVerificationCode.Meta):
        db_table = 'user_mobile_reset_code'
