from django.db import models
from django.utils import timezone

from apps.user.models import User
from apps.notification.sender import NotificationSender


class Note(models.Model):
    description = models.CharField(max_length=100, verbose_name="متن")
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
    student = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='user_notes',
        verbose_name='دریافت کننده'
    )
    feed_back = models.NullBooleanField(default=True, verbose_name='بازخورد')

    @staticmethod
    def send_notification_to_parents(child, note):
        receivers = []
        if child.mother:
            receivers.append(child.mother)
        if child.father:
            receivers.append(child.father)
        NotificationSender.NoteNotification(child, note, receivers)
        return True
