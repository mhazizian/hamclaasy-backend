from django.db import models
from django.utils import timezone
from apps.user.models import User


class Note(models.Model):
    text = models.CharField(max_length=100, verbose_name="متن")
    create_date = models.DateTimeField(default=timezone.now, verbose_name="زمان ایجاد")
    creator = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='created_notes',
        verbose_name='اعطا کننده',
    )
    klass = models.ForeignKey(
        'klass.Class',
        on_delete=models.CASCADE,
        related_name='klass_notes',
        db_index=True,
        verbose_name='کلاس'
    )
    owner = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='user_notes',
        verbose_name='دریافت کننده'
    )

