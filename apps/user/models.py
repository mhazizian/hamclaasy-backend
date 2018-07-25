import random
from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin
from django.contrib.auth.password_validation import get_default_password_validators
from django.contrib.auth.validators import UnicodeUsernameValidator
from django.core import validators
from django.db import models, transaction
from django.db.models import F
from django.utils import timezone
from django.utils.translation import ugettext_lazy as _
from django.contrib.postgres.fields import JSONField

from apps.file import public_files
from apps.file.models import File
from apps.klass.signals import student_info_updated, parent_joined_classes
from utils.common import get_random_5_digit, gen_random_string
from .managers import UserManager, hash_password, normalize_mobile
from utils.sms import sms_send
from utils import exc
from django.conf import settings

GENDER_CHOICES = (
    ('M', 'Male'),
    ('F', 'Female'),
)
TEACHER_KEYWORD = "teacher"
PARENT_KEYWORD = "parent"
STUDENT_KEYWORD = "student"

INVITED_USER_SCORE_INC = 100
INVITER_SCORE_INC = 150


def get_default_user_guide_state():
    DEFAULT_USER_GUIDE_STATE = {
        'site_drawer': False,
        'site_profile': False,
        'site_teacher_class': False,
        'site_teacher_dashboard': False,
        'site_parent_class': False,
        'site_parent_dashboard': False,

        'android_drawer': False,
        'android_profile': False,
        'android_teacher_class': False,
        'android_teacher_class_story': False,
        'android_teacher_class_announcement': False,
        'android_teacher_class_conversation': False,
        'android_teacher_dashboard': False,

        'android_parent_class': False,
        'android_parent_class_story': False,
        'android_parent_class_announcement': False,
        'android_parent_class_conversation': False,
        'android_parent_dashboard': False,
    }

    return DEFAULT_USER_GUIDE_STATE


def gen_user_friend_invite_code():
    while True:
        invite_code = gen_random_string(length=5)
        if not User.objects.filter(friend_invite_code=invite_code).exists():
            return invite_code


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
        null=True
    )
    has_new_password = models.BooleanField(default=True)

    # TODO : remove null=True for gender field
    gender = models.CharField(max_length=1, choices=GENDER_CHOICES, null=True)

    email = models.EmailField(blank=True, null=True)
    mobile = models.CharField(
        unique=True,
        db_index=True,
        max_length=settings.USER_MOBILE_MAX_LENGTH,
        validators=[validators.MinLengthValidator(settings.USER_MOBILE_MAX_LENGTH)],
        null=True,
        blank=True
    )
    first_name = models.CharField(max_length=settings.USER_FIRST_NAME_MAX_LENGTH, null=True, blank=True)
    last_name = models.CharField(max_length=settings.USER_LAST_NAME_MAX_LENGTH, null=True, blank=True)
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
    create_date = models.DateTimeField(_('create date'), default=timezone.now)

    # TODO : remove following field on migrating in production database
    _parent = models.ForeignKey(
        "User",
        related_name="prev_childes",
        blank=True,
        null=True,
    )

    mother = models.ForeignKey(
        "User",
        related_name="childes_of_mother",
        blank=True,
        null=True,
    )

    father = models.ForeignKey(
        "User",
        related_name="childes_of_father",
        blank=True,
        null=True,
    )

    image = models.ForeignKey(File, null=True)
    score = models.PositiveIntegerField(default=0)

    friend_invite_code = models.CharField(
        _("invite code user's friends"),
        max_length=5,
        default=None,
        # default=gen_user_friend_invite_code,
        # TODO : set null = False and unique = True in production server.
        null=True,
        # unique=True,
    )

    is_teacher = models.BooleanField(default=False)
    is_parent = models.BooleanField(default=False)
    is_student = models.BooleanField(default=False)

    is_busy = models.BooleanField(default=False)

    new_story_count_for_mother = models.PositiveSmallIntegerField(default=0)
    new_story_count_for_father = models.PositiveSmallIntegerField(default=0)

    new_announcement_count_for_mother = models.PositiveSmallIntegerField(default=0)
    new_announcement_count_for_father = models.PositiveSmallIntegerField(default=0)

    new_message_count_for_mother = models.PositiveSmallIntegerField(default=0)
    new_message_count_for_father = models.PositiveSmallIntegerField(default=0)

    new_content_count = models.PositiveSmallIntegerField(default=0)

    user_guide_seen_state = JSONField(default=get_default_user_guide_state)

    objects = UserManager()

    EMAIL_FIELD = 'email'
    USERNAME_FIELD = 'username'
    REQUIRED_FIELDS = []

    def get_full_name(self):
        full_name = '%s %s' % (self.first_name or '', self.last_name or '')
        return full_name.strip()

    def get_short_name(self):
        return self.username

    @property
    def childes(self):
        return self.childes_of_father if self.gender == 'M' else self.childes_of_mother

    def new_story_count_for_parent(self, user):
        return self.new_story_count_for_mother if user.id == self.mother_id else self.new_story_count_for_father

    def new_announcement_count_for_parent(self, user):
        return self.new_announcement_count_for_mother if user.id == self.mother_id else self.new_announcement_count_for_father

    def new_message_count_for_parent(self, user):
        return self.new_message_count_for_mother if user.id == self.mother_id else self.new_message_count_for_father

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

    @property
    def image_link(self):
        if self.image:
            return self.image.link
        return None

    @property
    def invite_link(self):
        # TODO : change invite_link in production server
        
        # return "https://backend.hamclassy.ir/api/users/invite-code/{}/".format(self.friend_invite_code)
        return "http://82.102.12.207/api/users/invite-code/{}/".format(self.friend_invite_code)

    @property
    def joined_classes_list(self):
        # TODO: Implement redis cashing for klass_list
        klass_list = [klass.id for klass in self.joined_classes.all()]
        return klass_list

    @property
    def joined_classes_teacher_list(self):
        # TODO: Implement redis cashing for teacher_list
        teacher_list = [klass.owner_id for klass in self.joined_classes.all()]
        return teacher_list

    def update_joined_classes_teacher_list(self):
        # TODO: Implement redis cashing for teacher_list
        pass

    def update_joined_classes_list(self):
        # TODO: Implement redis cashing for klass_list
        pass

    def get_parents_id(self):
        res = []
        if self.mother:
            res.append(self.mother_id)
        if self.father:
            res.append(self.father_id)

        return res

    # TODO : remove create_child func because it's been deprecated
    def create_child(self, first_name, last_name, gender, image_uuid, *args, **kwargs):
        uuid_found = False
        if gender == 'M':
            student_avatars = public_files.student_avatars_male
        else:
            student_avatars = public_files.student_avatars_female

        for student_avatar in student_avatars:
            if student_avatar['uuid'] == image_uuid:
                uuid_found = True
                break

        if uuid_found:
            try:
                image = File.objects.get(uuid=image_uuid)
            except File.DoesNotExist:
                raise exc.FileNotFoundException
        else:
            uuid = random.choice([obj['uuid'] for obj in student_avatars])
            image = File.objects.get(uuid=uuid)

        child = User(
            first_name=first_name,
            last_name=last_name,
            gender=gender,
            username=None,
            mobile=None,
            _parent=self,
            image=image,
            is_student=True
        )
        child.save()
        return child

    def update_user_guide_state(self, intro_type, action):
        if intro_type in self.user_guide_seen_state:
            self.user_guide_seen_state[intro_type] = action
            self.save()
        else:
            raise exc.ParametersIsNotValidException

    @classmethod
    def already_registered(cls, mobile):
        normalized_mobile = normalize_mobile(mobile)
        return cls.objects.filter(mobile=normalized_mobile).exists()

    @classmethod
    def signup(cls, mobile, password, code, image_uuid, first_name=None, last_name=None,
               gender=None, is_teacher=False, is_parent=False, is_busy=False):
        normalized_mobile = normalize_mobile(mobile)
        activation_code = ActivationCode.get_valid_code(identity=normalized_mobile, code=code, raise_exception=True)
        image = File.get_by_uuid(image_uuid)

        user = cls.objects.create_user(
            username=normalized_mobile,
            mobile=normalized_mobile,
            password=password,
            is_active=True,
            first_name=first_name,
            last_name=last_name,
            gender=gender,
            is_teacher=is_teacher,
            is_parent=is_parent,
            is_busy=is_busy,
            image=image
        )

        # Mark ActivationCode as used
        activation_code.is_used = True
        activation_code.save()

        return user

    @classmethod
    def reset_password(cls, mobile, password, code):
        normalized_mobile = normalize_mobile(mobile)

        mobile_reset_code = MobileResetCode.get_valid_code(identity=normalized_mobile, code=code, raise_exception=True)
        try:
            user = cls.objects.get(mobile=normalized_mobile)
        except cls.DoesNotExist:
            raise exc.UserNotFoundException

        user.update_password(password)

        # Mark ActivationCode as used
        mobile_reset_code.is_used = True
        mobile_reset_code.save()

    def change_password(self, current_password, new_password):
        if self.password != hash_password(self.create_date, current_password).decode():
            raise exc.CurrentPasswordIncorrectException
        self.update_password(new_password)

    def update_password(self, new_password):
        # Password validation
        password_validators = get_default_password_validators()
        for validator in password_validators:
            try:
                validator.validate(new_password, self)
            except Exception as e:
                raise exc.PasswordValidationException(message=e.messages)

        self._update_password(new_password)

    def _update_password(self, new_password):
        self.password = hash_password(self.create_date, new_password)
        self.has_new_password = True
        self.save()

    def __str__(self):
        if self.first_name == '' and self.last_name == '' and self.username == '':
            return '<no name>'

        if self.first_name == '' and self.last_name == '':
            return self.username or ''
        return (self.first_name or '') + ' ' + (self.last_name or '')

    def add_parent(self, parent, first_name, last_name, gender, image_uuid):
        """
        for students to add a new parent
        :return: None
        """

        if parent.gender == 'M' and self.father:
            raise exc.ChildAlreadyHasFatherException

        if parent.gender == 'F' and self.mother:
            raise exc.ChildAlreadyHasMotherException

        if parent.gender == 'M':
            self.father_id = parent.id
        else:
            self.mother_id = parent.id

        self.first_name = first_name
        self.last_name = last_name
        self.gender = gender

        if image_uuid:
            self.image = File.get_by_uuid(uuid=image_uuid)
        else:
            self.image = User.objects.get_rnd_image(self.gender, True)
        self.save(common_data_with_classes_is_changed=True)

        parent_joined_classes.send(sender=None, klass_ids=self.joined_classes.all(), parent=parent, student=self)

    def save(self, common_data_with_classes_is_changed=False, *args, **kwargs):
        if common_data_with_classes_is_changed and self.is_student:
            student_info_updated.send(sender=self.__class__, student=self)

        return super(User, self).save(*args, **kwargs)


class BaseVerificationCode(models.Model):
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
        self.code = self.generate_code()
        self.is_used = False
        self.last_generated_date = timezone.now()
        self.save()

    def get_expiration_date_time(self):
        return self.last_generated_date + self.expiry_duration

    def send_via_sms(self):
        sms_send(self.identity, self.code)

    @classmethod
    def get_valid_code(cls, identity, code, raise_exception=True):
        try:
            verification_code = cls.objects.get(identity=identity, _code=code)
        except cls.DoesNotExist:
            if raise_exception:
                raise exc.VerificationCodeIsNotValidException
            return False

        if verification_code.is_used:
            if raise_exception:
                raise exc.VerificationCodeAlreadyUsedException
            return False

        if verification_code.is_expired():
            if raise_exception:
                raise exc.VerificationCodeIsExpiredException
            return False

        return verification_code

    class Meta:
        abstract = True


class ActivationCode(BaseVerificationCode):
    """ActivationCode for user registration"""
    sms_message = 'لطفا جهت ورود به «هم‌كلاسي» از كد {} استفاده نماييد.'

    class Meta:
        db_table = 'user_activation_code'

    def is_valid(self, code, raise_exception=True):
        if self.get_expiration_date_time() < timezone.now():
            raise exc.VerificationCodeIsExpiredException

        if str(self.code) != code:
            if raise_exception:
                raise exc.VerificationCodeIsNotValidException
            return False
        return True


class MobileResetCode(BaseVerificationCode):
    """MobileResetCode for user mobile rest """
    sms_message = 'کد جدید شما: {}'

    class Meta:
        db_table = 'user_mobile_reset_code'


class UserInvitations(models.Model):
    """User Invitations Table"""
    inviter = models.ForeignKey(User)
    invited_mobile = models.CharField(
        "registered mobile number",
        unique=True,
        db_index=True,
        max_length=12,
        validators=[validators.MinLengthValidator(12)],
    )
    # is_active = models.BooleanField(default=True)
    create_date = models.DateTimeField(_('create date'), default=timezone.now)

    def apply_score(self):
        # if self.is_active:

        with transaction.atomic():
            locked_inviter = User.objects.select_for_update().get(id=self.inviter_id)
            locked_inviter.score += INVITER_SCORE_INC
            locked_inviter.save()

        User.objects.filter(username=self.invited_mobile).update(score=INVITED_USER_SCORE_INC)

        # TODO : send notification to inviter.

        self.delete()
        # self.is_active = False
        # self.save()

    @classmethod
    def create(cls, user, mobile_number):
        if User.objects.filter(mobile=mobile_number).exists():
            raise exc.MobileAlreadyTakenException

        if cls.objects.filter(invited_mobile=mobile_number).exists():
            raise exc.MobileAlreadyTakenException

        user_invitations = cls(
            inviter=user,
            invited_mobile=mobile_number
        )
        user_invitations.save()

        return user_invitations
