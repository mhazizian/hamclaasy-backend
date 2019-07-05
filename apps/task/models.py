from django.db import models
from django.utils import timezone

from apps.klass.models import Class
from apps.user.models import User

TASK_CHOICES = (
    ('NS', 'not yet submitted'),
    ('PA', 'pending approval'),
    ('AT', 'approved task')
)


class Task(models.Model):
    title = models.CharField(max_length=100, verbose_name='عنوان فعالیت')
    book_name = models.CharField(max_length=100, verbose_name='نام کتاب')
    description = models.TextField(verbose_name='توضیحات فعالیت')
    create_date = models.DateTimeField(default=timezone.now, verbose_name='رمان ایجاد فعالیت')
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

    # all the student in class will be on this task, but by copying student here too we will prevent more query .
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
        ordering = ['create_date']

    def __str__(self):
        return self.title


class TaskStudent(models.Model):
    task = models.ForeignKey(Task, on_delete=models.CASCADE, verbose_name='تکلیف')
    student = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name='دانش آموز')
    klass = models.ForeignKey(Class, on_delete=models.CASCADE, verbose_name='کلاس')
    status = models.CharField(max_length=2, default='NS', verbose_name='وظعیت تکلیف', choices=TASK_CHOICES)

    class Meta:
        verbose_name = 'تکلیف کلاس '
        verbose_name_plural = 'تکالیف کلاس'
        ordering = ['klass']

    def __str__(self):
        return "%s - %s" % (self.task.title, self.student.get_full_name)

    @classmethod
    def create(cls, task, student, klass):
        task_student = cls(
            task=task,
            sudent=student,
            klass=klass,
        )
        task_student.save()
        return task_student
