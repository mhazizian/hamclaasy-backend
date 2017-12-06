from django.db import models
from django.utils import timezone

from apps.user.models import User


class Class(models.Model):
    owner = models.ForeignKey(User, on_delete=models.CASCADE)
    title = models.CharField(max_length=100)
    create_date = models.DateTimeField('تاریخ ایجاد', default=timezone.now)
