from enum import Enum

from django.db import models
from django.utils import timezone
from django.utils.translation import ugettext_lazy as _
from django.db import connection

from apps.conversation.models import Message
from apps.file.models import File
from apps.user.models import User
from utils import exc
from utils.common import dict_fetchall
from .managers import ClassManager
from .raw_queries import get_student_info_raw_query
from utils import notification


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
)

SCHOOL_NAME_CHOICES = (
    ('S1', 'سراج'),
)


class Class(models.Model):
    school_name = models.CharField(max_length=100, null=True, default=None)
    title = models.CharField(max_length=100, null=True, default=None)
    grade = models.CharField(max_length=2, choices=GRADE_CHOICES)

    create_date = models.DateTimeField(default=timezone.now)
    gender = models.CharField(max_length=1, choices=GENDER_CHOICES)
    description = models.CharField(_('class description'), max_length=500, null=True, default=None)

    image = models.ForeignKey(File, null=True)

    owner = models.ForeignKey(
        User,
        related_name='owned_classes',
        related_query_name='owned_class',
        on_delete=models.CASCADE
    )
    students = models.ManyToManyField(
        User,
        through='ClassStudentMembership',
        related_name="joined_classes",
        related_query_name='joined_class',
        blank=True,
    )

    pending_students = models.ManyToManyField(
        User,
        through='ClassStudentMembershipRequest',
        related_name="requested_classes",
        related_query_name='requested_class',
        blank=True,
    )

    invite_code = models.CharField(
        _('invite code for Class'),
        max_length=10,
        unique=True,
    )
    objects = ClassManager()

    @property
    def students_count(self):
        return self.students.count()

    @property
    def pending_students_count(self):
        return self.pending_students.count()

    @property
    def image_link(self):
        return self.image.link

    @property
    def parents_list(self):
        parents_list = [student._parent_id for student in self.students.all() if student._parent]
        return parents_list

    @property
    def grade_caption(self):
        for grade in GRADE_CHOICES:
            if grade[0] == self.grade:
                return grade[1]

    @property
    def school_name_caption(self):
        for school in SCHOOL_NAME_CHOICES:
            if school[0] == self.school_name:
                return school[1]

    @property
    def welcome_message(self):
        return "سلام، خوش آمدید"

    @property
    def caption(self):
        if self.title:
            return (self.school_name or '') + " ، " + self.title
        return self.school_name + " ، " + self.grade_caption

    def update_parents_list(self):
        pass

    def student_remove(self, student):
        try:
            membership = ClassStudentMembership.objects.get(klass=self, student=student)
        except ClassStudentMembership.DoesNotExist:
            raise exc.StudentIsNotInClassException()

        membership.delete()
        student.update_joined_classes_list()
        self.update_parents_list()

    def accept_student(self, student):
        try:
            request_obj = ClassStudentMembershipRequest.objects.get(student=student, klass=self)
        except ClassStudentMembershipRequest.DoesNotExist:
            raise exc.StudentIsNotInClassException

        ClassStudentMembership.create(
            student=student,
            klass=self,
            join_method=request_obj.join_method,
            request_date=request_obj.request_date,
        )
        request_obj.delete()

        self.owner.new_join_class_request_count -= 1
        self.owner.save()

        student.update_joined_classes_list()
        self.update_parents_list()

        Message.create_first_message(
            text=self.welcome_message,
            parent_id=student._parent_id,
            teacher_id=self.owner_id,
            sender=self.owner,
            force_first_message=True,
        )

    def decline_student(self, student):
        try:
            request_obj = ClassStudentMembershipRequest.objects.get(student=student, klass=self)
        except ClassStudentMembershipRequest.DoesNotExist:
            raise exc.StudentIsNotInClassException

        request_obj.delete()

        self.owner.new_join_class_request_count -= 1
        self.owner.save()

    def join_klass_request(self, student, join_method):
        if not student.is_student:
            raise exc.UserIsNotStudentException

        if self.students.filter(id=student.id).exists() or self.pending_students.filter(id=student.id).exists():
            return

        self.gender_match(self, student)
        ClassStudentMembershipRequest.create(
            student=student,
            klass=self,
            join_method=join_method,
        )

        self.owner.new_join_class_request_count += 1
        self.owner.save()

    def get_students_info(self):
        raw_query = get_student_info_raw_query(self.id)
        cursor = connection.cursor()
        cursor.execute(raw_query)
        return dict_fetchall(cursor)

    def inc_post_count_for_parents(self, post_type):
        # TODO : move to background.
        parents = []
        for student in self.students.all():
            if student.parent and not (student.parent in parents):
                parents.append(student.parent)

        for parent in parents:
            if post_type == 'S':
                parent.new_story_count += 1
            elif post_type == 'A':
                parent.new_announcement_count += 1
            parent.save()




    @staticmethod
    def add_student_request(invite_code, student, class_join_method):
        try:
            klass = Class.objects.get(invite_code=invite_code.upper())
        except Class.DoesNotExist:
            raise exc.ClassNotFoundException

        klass.join_klass_request(student, class_join_method)
        return klass

    @classmethod
    def gender_match(cls, klass, user):
        if klass.gender == 'B':
            return
        if not klass.gender == user.gender:
            raise exc.UserGenderDoesNotMatchWithClassException

    def __str__(self):
        return (self.title or '') + " " + (self.grade or '')


class ClassStudentMembership(models.Model):
    klass = models.ForeignKey(Class, on_delete=models.CASCADE)
    student = models.ForeignKey(User, on_delete=models.CASCADE)

    joined_date = models.DateTimeField(default=timezone.now)
    join_method = models.CharField(max_length=1, choices=CLASS_JOIN_METHOD_CHOICES)

    @classmethod
    def create(cls, student, klass, join_method, request_date):
        class_student = ClassStudentMembership(
            klass=klass,
            student=student,
            join_method=join_method,
            joined_date=request_date,
        )
        class_student.save()

    class Meta:
        db_table = 'klass_class_student_membership'
        unique_together = ("klass", "student")
        # ordering = ['-joined_date']
        # student's should be sorted by their last_name


class ClassStudentMembershipRequest(models.Model):
    klass = models.ForeignKey(Class, on_delete=models.CASCADE)
    student = models.ForeignKey(User, on_delete=models.CASCADE)

    request_date = models.DateTimeField(default=timezone.now)
    join_method = models.CharField(max_length=1, choices=CLASS_JOIN_METHOD_CHOICES)

    def send_notification(self):
        notification.send_message_to_user(
            user=self.klass.owner,
            title="درخواست عضویت در کلاس",
            data={
                # TODO : write all notification keys in one place
                "key": "JoinClassRequest",
                "student": {
                    "id": self.student_id,
                    "first_name": self.student.first_name,
                    "last_name": self.student.last_name,
                    "link": self.student.image_link
                },
                "class": {
                    "id": self.klass_id,
                    "school_name": self.klass.school_name,
                    "title": self.klass.title,
                    "grade": self.klass.grade_caption,
                    "image": self.klass.image_link
                }
            }
        )

    @classmethod
    def create(cls, student, klass, join_method):
        class_student_request = ClassStudentMembershipRequest(
            klass=klass,
            student=student,
            join_method=join_method,
        )
        class_student_request.save()
        class_student_request.send_notification()

        return class_student_request

    class Meta:
        db_table = 'klass_class_student_membership_request'
        unique_together = ("klass", "student")
        ordering = ['-request_date']
