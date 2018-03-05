from django.utils import timezone
from django.db import models


class FAQ(models.Model):
    question = models.TextField()
    answer = models.TextField()
    order = models.IntegerField(db_index=True)
    create_date = models.DateTimeField(default=timezone.now)
