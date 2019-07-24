from enum import Enum
from django.conf import settings
from django.db import models
from django.utils import timezone
from django.utils.translation import ugettext_lazy as _
from django.db import connection
from django.core import validators

from apps.conversation.models import Message, Conversation, MESSAGE_TYPE_CODES
from apps.file.models import File
from apps.notification.sender import NotificationSender
from apps.user.models import User
from utils import exc
from utils.common import dict_fetchall, gen_random_string, gen_random_digit
from .managers import ClassManager, ClassStudentMembershipManager
from .raw_queries import get_student_info_raw_query


class ClassJoinMethod(Enum):
    BY_STUDENT = 'S'
    BY_PARENT = 'P'
    BY_TEACHER = 'T'

    @classmethod
    def choices(cls):
        return [choice.value for choice in list(cls)]


GENDER_CHOICES = (
    ('M', 'Male'),
    ('F', 'Female'),
    ('B', 'Mixed')
)

CLASS_JOIN_METHOD_CHOICES = (
    (ClassJoinMethod.BY_STUDENT.value, 'By him self'),
    (ClassJoinMethod.BY_PARENT.value, 'By his parent'),
    (ClassJoinMethod.BY_TEACHER.value, 'By class teacher'),
)

GRADE_CHOICES = (
    ('M', "مهد"),
    ('P1', "پیش‌دبستانی اول"),
    ('P2', "پیش‌دبستانی دوم"),
    ('E1', "پایه اول"),
    ('E2', "پایه دوم"),
    ('E3', "پایه سوم"),
    ('E4', "پایه چهارم"),
    ('E5', "پایه پنجم"),
    ('E6', "پایه ششم"),
    ('SE', "سایر"),
    ('MP', "چند پایه"),
)

GRADE_CHOICES_CAPTION = {}
for grade in GRADE_CHOICES:
    GRADE_CHOICES_CAPTION[grade[0]] = grade[1]


def gen_class_invite_code():
    while True:
        invite_code = gen_random_string(length=5)
        if not Class.objects.filter(invite_code=invite_code).exists():
            return invite_code


def gen_class_membership_invite_code():
    while True:
        invite_code = gen_random_string(length=5)
        if not ClassStudentMembership.objects.filter(invite_code=invite_code).exists():
            return invite_code


class Class(models.Model):
    school_name = models.CharField(max_length=100, null=True, default=None)
    title = models.CharField(max_length=100, null=True, default=None)
    grade = models.CharField(max_length=2, choices=GRADE_CHOICES)

    create_date = models.DateTimeField(default=timezone.now)
    gender = models.CharField(max_length=1, choices=GENDER_CHOICES)
    description = models.CharField(_('class description'), max_length=500, null=True, default=None)

    image = models.ForeignKey(File, null=True, related_name='+', on_delete=models.SET_NULL)
    banner = models.ForeignKey(File, null=True, related_name='+', on_delete=models.SET_NULL)

    owner = models.ForeignKey(
        User,
        related_name='owned_classes',
        related_query_name='owned_class',
        on_delete=models.CASCADE
    )
    students = models.ManyToManyField(
        User,
        through='ClassStudentMembership',
        through_fields=('klass', 'student'),
        related_name="joined_classes",
        related_query_name='joined_class',
        blank=True,
    )
    co_teachers = models.ManyToManyField(
        User,
        related_name='classes_as_co_teacher',
        through='ClassCoTeacherMembership',
        blank=True
    )

    pending_students = models.ManyToManyField(
        User,
        through='ClassStudentMembershipRequest',
        related_name="requested_classes",
        related_query_name='requested_class',
        blank=True,
    )
    school = models.ForeignKey(
        'school.School',
        null=True,
        default=None,
        related_name="klasses",
        on_delete=models.SET_NULL
    )

    invite_code = models.CharField(
        _('invite code for Class'),
        max_length=10,
        unique=True,
        default=gen_class_invite_code,
    )
    pinned_post = models.OneToOneField(
        'post.Post',
        null=True,
        blank=True,
        on_delete=models.SET_NULL
    )
    is_test_class = models.BooleanField(default=False)
    new_message_count = models.PositiveSmallIntegerField(default=0)

    objects = ClassManager()

    @property
    def students_count(self):
        # TODO : if necessary, user an integer field for it
        return self.students.count()

    @property
    def pending_students_count(self):
        # TODO : if necessary, user an integer field for it
        return self.pending_students.count()

    @property
    def image_link(self):
        return self.image.link

    @property
    def banner_link(self):
        return self.banner.link

    @property
    def parents_list(self):
        parents_list = [student._parent_id for student in self.students.all() if student._parent]
        return parents_list

    @property
    def grade_caption(self):
        return GRADE_CHOICES_CAPTION[self.grade]

    @property
    def welcome_message(self):
        return "ولی گرامی سلام\n" \
               "در این بخش قرار است همدیگر را از عملکرد فرزند عزیزتان در مدرسه و خانه مطلع کنیم.\n" \
               "تلاش کنیم هر دو در موفقیت او سهیم باشیم.\n" \
               "متشکرم"

    @property
    def caption(self):
        if self.title and not self.school_name:
            return self.title

        if self.title and self.school_name:
            return self.title + "، " + (self.school_name or '')

        return self.school_name + "، " + self.grade_caption

    def remove_student(self, student):
        try:
            membership = ClassStudentMembership.objects.get(klass=self, student=student)
        except ClassStudentMembership.DoesNotExist:
            raise exc.StudentIsNotInClassException()

        membership.delete()

    def accept_student(self, student, send_first_message_notification=True,
                       announce_posts_to_new_student=True):

        try:
            request_obj = ClassStudentMembershipRequest.objects.get(student=student, klass=self)
        except ClassStudentMembershipRequest.DoesNotExist:
            raise exc.StudentIsNotInClassException

        join_method = request_obj.join_method
        request_date = request_obj.request_date

        request_obj.delete()

        ClassStudentMembership.objects.create(
            student=student,
            klass=self,
            join_method=join_method,
            joined_date=request_date,
            announce_posts_to_new_student=announce_posts_to_new_student,
        )

        # TODO : can be overwritten using signals
        # TODO : in new scenario for handling conversation, this part need to be overwritten:
        Message.create_first_message(
            text=self.welcome_message,
            # TODO : change following line after redevelopment of conversation app
            parent_id=(student.mother_id if student.mother else student.father_id),
            teacher_id=self.owner_id,
            sender=self.owner,
            force_first_message=True,
            send_notification=send_first_message_notification,
            type_code=MESSAGE_TYPE_CODES['SYSTEM']

        )

    def decline_student(self, student):
        try:
            request_obj = ClassStudentMembershipRequest.objects.get(student=student, klass=self)
        except ClassStudentMembershipRequest.DoesNotExist:
            raise exc.StudentIsNotInClassException

        request_obj.delete()

    def join_klass_request(self, student, join_method, raise_exception=False, ):
        if not student.is_student:
            raise exc.UserIsNotStudentException

        if self.is_test_class:
            raise exc.JoinClassTestException

        if self.students.filter(id=student.id).exists():
            if raise_exception:
                raise exc.StudentAlreadyJoinedClassException
            return

        if self.pending_students.filter(id=student.id).exists():
            if raise_exception:
                raise exc.StudentAlreadyRequestedJoinClassException
            return

        self.gender_match(self, student)
        ClassStudentMembershipRequest.create(
            student=student,
            klass=self,
            join_method=join_method,
        )

    def get_students_info(self):
        raw_query = get_student_info_raw_query(self.id)
        cursor = connection.cursor()
        cursor.execute(raw_query)
        return dict_fetchall(cursor)

    @staticmethod
    def add_student_request(invite_code, student, class_join_method, raise_exception=False):
        try:
            klass = Class.objects.get(invite_code=invite_code.upper())
        except Class.DoesNotExist:
            raise exc.ClassNotFoundException

        klass.join_klass_request(student, class_join_method, raise_exception=raise_exception)
        return klass

    @classmethod
    def gender_match(cls, klass, user):
        if klass.gender == 'B':
            return
        if not klass.gender == user.gender:
            raise exc.UserGenderDoesNotMatchWithClassException

    def __str__(self):
        return self.caption


class ClassStudentMembership(models.Model):
    klass = models.ForeignKey(Class, on_delete=models.CASCADE)
    student = models.ForeignKey(User, on_delete=models.CASCADE)

    # local information of student inside of class:
    first_name = models.CharField(max_length=settings.USER_FIRST_NAME_MAX_LENGTH, null=True, blank=True)
    last_name = models.CharField(max_length=settings.USER_LAST_NAME_MAX_LENGTH, null=True, blank=True)
    gender = models.CharField(max_length=1, choices=GENDER_CHOICES)

    # student global information, used for faster queries
    mother = models.ForeignKey(
        User, null=True, default=None, blank=True, related_name="+", on_delete=models.SET_NULL
    )
    father = models.ForeignKey(
        User, null=True, default=None, blank=True, related_name='+', on_delete=models.SET_NULL
    )
    # TODO : change `image` to `image_link` for better performance
    image = models.ForeignKey(File, null=True, on_delete=models.SET_NULL)

    invite_code = models.CharField(
        _('invite code for Class Membership'),
        max_length=6,
        unique=True,
        default=gen_class_membership_invite_code,
    )

    mother_mobile = models.CharField(
        max_length=settings.USER_MOBILE_MAX_LENGTH,
        validators=[validators.MinLengthValidator(settings.USER_MOBILE_MAX_LENGTH)],
        null=True,
        blank=True
    )
    father_mobile = models.CharField(
        max_length=settings.USER_MOBILE_MAX_LENGTH,
        validators=[validators.MinLengthValidator(settings.USER_MOBILE_MAX_LENGTH)],
        null=True,
        blank=True
    )

    joined_date = models.DateTimeField(
        verbose_name='زمان متصل شدن دانش‌آموز به اولیا خود',
        null=True,
        blank=True,
    )
    create_date = models.DateTimeField(
        verbose_name='زمان ایجاد دانش آموز در کلاس',
        default=timezone.now,
    )
    join_method = models.CharField(max_length=1, choices=CLASS_JOIN_METHOD_CHOICES)

    objects = ClassStudentMembershipManager()

    class Meta:
        db_table = 'klass_class_student_membership'
        unique_together = ("klass", "student")
        ordering = ['last_name']

    @property
    def klass_owner(self):
        return self.klass.owner

    @property
    def image_link(self):
        return self.image.link

    def update_join_date(self):
        if not self.joined_date:
            ClassStudentMembership.objects.filter(id=self.id).update(joined_date=timezone.now())
            # self.joined_date = timezone.now()
            # self.save()

    def delete(self, **kwargs):
        student = self.student
        self.student.update_joined_classes_list()
        Conversation.objects.filter(student=self.student, klass=self.klass).delete()
        # TODO : complete deleting a student from class

        res = super(ClassStudentMembership, self).delete(**kwargs)
        if (not student.mother) and (not student.father):
            student.delete()

        return res

    @classmethod
    def get_by_invite_code(cls, invite_code):
        try:
            membership = cls.objects.get(invite_code=invite_code)
        except cls.DoesNotExist:
            raise exc.InvalidInviteCodeException

        return membership


class ClassStudentMembershipRequest(models.Model):
    klass = models.ForeignKey(Class, on_delete=models.CASCADE)
    student = models.ForeignKey(User, on_delete=models.CASCADE)

    request_date = models.DateTimeField(default=timezone.now)
    join_method = models.CharField(max_length=1, choices=CLASS_JOIN_METHOD_CHOICES)

    @classmethod
    def create(cls, student, klass, join_method):
        class_student_request = ClassStudentMembershipRequest(
            klass=klass,
            student=student,
            join_method=join_method,
        )
        class_student_request.save()
        NotificationSender.NewJoinClassRequest(klass.owner_id, klass, student)

        return class_student_request

    class Meta:
        db_table = 'klass_class_student_membership_request'
        unique_together = ("klass", "student")
        ordering = ['-request_date']


class ClassCoTeacherMembership(models.Model):
    klass = models.ForeignKey(Class, on_delete=models.CASCADE)
    co_teacher = models.ForeignKey(User, on_delete=models.CASCADE)

    add_student_permission = models.BooleanField(default=True)
    edit_student_permission = models.BooleanField(default=True)
    remove_student_permission = models.BooleanField(default=True)

    add_story_permission = models.BooleanField(default=True)
    edit_story_permission = models.BooleanField(default=True)
    remove_story_permission = models.BooleanField(default=True)

    add_announcement_permission = models.BooleanField(default=True)
    edit_announcement_permission = models.BooleanField(default=True)
    remove_announcement_permission = models.BooleanField(default=True)

    add_badge_permission = models.BooleanField(default=True)
    edit_badge_permission = models.BooleanField(default=True)
    remove_badge_permission = models.BooleanField(default=True)
    assign_badge_permission = models.BooleanField(default=True)

    conversation_access_permission = models.BooleanField(default=True)

    add_group_permission = models.BooleanField(default=True)
    edit_group_permission = models.BooleanField(default=True)
    remove_group_permission = models.BooleanField(default=True)

    @classmethod
    def get_class_co_teacher(cls, user, klass):
        co_teacher = ClassCoTeacherMembership.objects.filter(klass=klass, co_teacher=user)
        if not co_teacher.exists():
            raise exc.UserIsNotCoTeacherOfTheClass
        return co_teacher.first()


CO_TEACHER_PERMISSIONS = (
    'add_student_permission', 'edit_student_permission', 'remove_student_permission',
    'add_story_permission', 'edit_story_permission', 'remove_story_permission',
    'add_announcement_permission', 'edit_announcement_permission', 'remove_announcement_permission',
    'add_badge_permission', 'edit_badge_permission', 'remove_badge_permission', 'assign_badge_permission',
    'conversation_access_permission',
    'add_group_permission', 'edit_group_permission', 'remove_group_permission'
)
