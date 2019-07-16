from django.db import models
from django.utils import timezone

from apps.klass.models import Class
from apps.user.models import User
from apps.notification.sender import NotificationSender

from celery.task.control import revoke

from rest_framework.generics import get_object_or_404


def max_expiration_date():
    now = timezone.now()
    return now + timezone.timedelta(days=7)


class Task(models.Model):
    title = models.CharField(max_length=100, verbose_name='عنوان تکلیف')
    book_name = models.CharField(max_length=100, null=True, verbose_name='نام کتاب مرتبط')
    description = models.TextField(verbose_name='توضیحات تکلیف')
    create_date = models.DateTimeField(default=timezone.now, verbose_name='زمان ایجاد تکلیف')
    expiration_date = models.DateTimeField(default=max_expiration_date, verbose_name='تاریخ پایان تکلیف')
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
        verbose_name='کلاس مرتبط',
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
    celery_task_id = models.CharField(max_length=50, blank=True, null=True)
    students_done_count = models.PositiveSmallIntegerField(default=0,
                                                           verbose_name='تعداد دانش آموزانی که تکلیف را انجام داده اند.')

    class Meta:
        verbose_name = 'تکلیف'
        verbose_name_plural = 'تکالیف'

    def __str__(self):
        return self.title

    def send_notification_expiration(self):
        if self.creator:
            NotificationSender.ExpirationTaskNotification(self)

    def expired(self):
        revoke(self.celery_task_id, terminate=True)
        self.task_expired = True
        self.save()

    def submit_task_result(self, students_not_done_task):
        from apps.tasks.tasks import update_students_done_count
        students_in_task = self.students.all()
        for student in students_in_task:
            student_task = get_object_or_404(TaskStudent, student=student, task=self)
            if student.id in students_not_done_task:
                student_task.student_task_status = False
            else:
                student_task.student_task_status = True
            student_task.save()
        update_students_done_count.delay(task_id=self.id)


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
        cls.send_notification_to_parents(student, task)
        return task_student

    @staticmethod
    def send_notification_to_parents(child, task):
        receivers = []
        if child.mother:
            receivers.append(child.mother)
        if child.father:
            receivers.append(child.father)
        NotificationSender.TaskNotification(child, task, receivers)
        return True

    @classmethod
    def student_task_status_count(cls, student, klass_id):
        return (
            cls.objects.filter(task__klass__id=klass_id, student=student, student_task_status=True).distinct().count(),
            cls.objects.filter(task__klass__id=klass_id, student=student, student_task_status=False).distinct().count()
        )

    @classmethod
    def student_task(cls, student_id, klass_id):
        return cls.objects.filter(task__klass__id=klass_id, student_id=student_id).distinct()
