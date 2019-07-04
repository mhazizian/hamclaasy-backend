from django.db import models
from django.utils import timezone

from utils.common import gen_random_string

GENDER_CHOICES = (
    ('M', 'Male'),
    ('F', 'Female'),
    ('B', 'Mixed')
)


def gen_class_invite_code():
    while True:
        join_code = gen_random_string(length=5)
        if not School.objects.filter(join_code=join_code).exists():
            return join_code


class School(models.Model):
    name = models.CharField(max_length=50)
    province = models.CharField(max_length=20)
    city = models.CharField(max_length=20)
    gender = models.CharField(max_length=1, choices=GENDER_CHOICES)
    address = models.CharField(max_length=200)

    join_code = models.CharField(max_length=6, default=gen_class_invite_code)
    manager = models.ForeignKey(
        'user.User',
        related_name="owned_schools",
        on_delete=models.SET_NULL,
        null=True,
    )

    create_date = models.DateTimeField(default=timezone.now)

    @property
    def klasses_count(self):
        return self.klasses.count()


class JoinRequestSchool(models.Model):
    school = models.ForeignKey(
        School,
        on_delete=models.CASCADE,
    )
    klass = models.ForeignKey(
        'klass.Class',
        on_delete=models.CASCADE,
    )

    applicant_id = models.ForeignKey(
        'user.User',
        on_delete=models.CASCADE,
    )

    request_date = models.DateTimeField(default=timezone.now)
    confirm_date = models.DateTimeField(null=True, default=None)
