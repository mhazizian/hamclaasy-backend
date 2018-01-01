from enum import Enum

from django.db import models
from django.utils import timezone
from django.utils.translation import ugettext_lazy as _

from apps.user.models import User
from utils import exc
from .managers import ClassManager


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
    ('E1', "1st grade on elementarySchool"),
    ('E2', "2nd grade on elementarySchool"),
    ('E3', "3rd grade on elementarySchool"),
    ('E4', "4th grade on elementarySchool"),
    ('E5', "5th grade on elementarySchool"),
    ('E6', "6th grade on elementarySchool"),
    ('SE', "Something else"),
)


class Class(models.Model):
    title = models.CharField(max_length=100)
    create_date = models.DateTimeField(default=timezone.now)
    gender = models.CharField(max_length=1, choices=GENDER_CHOICES)
    grade = models.CharField(max_length=2, choices=GRADE_CHOICES)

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

    invite_code = models.CharField(
        _('invite code for Class'),
        max_length=10,
        unique=True,
    )

    # image = models.ImageField()

    @property
    def students_count(self):
        return self.students.count()

    objects = ClassManager()

    def student_add(self, student, class_join_method):
        if not student.is_student:
            raise exc.UserIsNotStudentException

        if not self.students.filter(id=student.id).exists():
            self.gender_match(self, student)
            ClassStudentMembership.create(student, self, class_join_method)

    def student_remove(self, student):
        try:
            membership = ClassStudentMembership.objects.get(klass=self, student=student)
        except ClassStudentMembership.DoesNotExist:
            raise exc.StudentIsNotInClassException()

        membership.delete()

    @staticmethod
    def add_student(invite_code, student, class_join_method):
        try:
            klass = Class.objects.get(invite_code=invite_code)
        except Class.DoesNotExist:
            raise exc.ClassNotFoundException

        klass.student_add(student, class_join_method)
        return klass

    @classmethod
    def gender_match(cls, klass, user):
        if klass.gender == 'B':
            return
        if not klass.gender == user.gender:
            raise exc.UserGenderDoenNotMatchWithClassException

    def __str__(self):
        return self.title + " " + self.grade


class ClassStudentMembership(models.Model):
    klass = models.ForeignKey(Class, on_delete=models.CASCADE)
    student = models.ForeignKey(User, on_delete=models.CASCADE)

    joined_date = models.DateTimeField(default=timezone.now)
    join_method = models.CharField(max_length=1, choices=CLASS_JOIN_METHOD_CHOICES)

    @classmethod
    def create(cls, student, klass, join_method):
        class_student = ClassStudentMembership(
            klass=klass,
            student=student,
            join_method=join_method,
        )
        class_student.save()

    class Meta:
        db_table = 'klass_class_student_membership'
        unique_together = ("klass", "student")
