from django.db import models
from django.utils import timezone

from apps.klass.models import Class
from apps.user.models import User


class Task(models.Model):
    title = models.CharField(max_length=100, verbose_name='عنوان فعالیت')
    book_name = models.CharField(max_length=100, verbose_name='نام کتاب')
    description = models.TextField(verbose_name='توضیحات فعالیت')
    create_date = models.DateTimeField(default=timezone.now, verbose_name='رمان ایجاد فعالیت')
    expiration_date = models.DateTimeField(default=timezone.now()+timezone.timedelta(days=7), verbose_name='تاریخ پایان تکلیف')
    task_expired = models.BooleanField(default=False, verbose_name='اتمام مهلت تکلیف')
    # TODO: Ask what should happen after the user and klass is deleted.
    creator = models.ForeignKey(
        User,
        related_name='task_created',
        null=True,
        on_delete=models.SET_NULL,
        verbose_name='ایحاد کننده',
    )

    klass = models.ForeignKey(
        Class,
        related_name='klass_task',
        on_delete=models.CASCADE,
        verbose_name='کلاس',
    )

    # prevent more query by adding student of class here too.
    students = models.ManyToManyField(
        User,
        through='TaskStudent',
        through_fields=('task', 'student'),
        related_name='class_students',
        related_query_name='class_student',
        blank=True,
        verbose_name='دانش آموزان کلاس'
    )

    class Meta:
        verbose_name = 'تکلیف'
        verbose_name_plural = 'تکالیف'
        ordering = ['klass', 'task_expired']

    def __str__(self):
        return self.title


class TaskStudent(models.Model):
    task = models.ForeignKey(Task, on_delete=models.CASCADE, verbose_name='تکلیف')
    student = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name='دانش آموز')
    student_task_status = models.BooleanField(default=False, verbose_name='وظعیت تکلیف')

    class Meta:
        verbose_name = 'تکلیف کلاس '
        verbose_name_plural = 'تکالیف کلاس'

    def __str__(self):
        return "%s - %s" % (self.task.title, self.student.get_full_name)

    @classmethod
    def create(cls, task, student, student_task_status=False):
        task_student = cls(
            task=task,
            student=student,
            student_task_status=student_task_status
        )
        task_student.save()
        return task_student
