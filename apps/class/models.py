from django.db import models
from django.utils import timezone
from django.utils.translation import ugettext_lazy as _

from apps.user.models import User
from .managers import ClassManager

GENDER_CHOICES = (
    ('M', 'Male'),
    ('F', 'Female'),
    ('B', 'Mixed')
)


class Class(models.Model):
    title = models.CharField(max_length=100)
    create_date = models.DateTimeField(default=timezone.now)
<<<<<<< HEAD
    gender = models.CharField(max_length=1, choices=GENDER_CHOICES)

    owner = models.ForeignKey(
        User,
        related_name='owned_classes',
        related_query_name='owned_class',
        on_delete=models.CASCADE
    )
    students = models.ManyToManyField(
        User,
        related_name="joined_classes",
        related_query_name='joined_class',
        blank=True,
    )

    invite_code = models.CharField(
        _('invite link for Class'),
        max_length=10,
        unique=True,
    )

    # avatart = models.ImageField()

    objects = ClassManager()
=======
>>>>>>> 6ad725b406f9b2c84c126e22b70a2dfccc6454bf
