from django.db import models
from django.contrib.postgres.fields import JSONField
from django.utils import timezone
from django.utils.translation import ugettext_lazy as _
from fcm_django.models import FCMDevice

from apps.notification.sender import NotificationSender
from apps.user.models import User


def delete_device_by_id(user, device_id):
    FCMDevice.objects.filter(user=user, device_id=device_id).delete()


class MulticastNotification(models.Model):
    creator = models.ForeignKey(User, null=True, on_delete=models.SET_NULL)
    icon = models.ForeignKey('file.File', null=True, default=None, blank=True, on_delete=models.SET_NULL)
    image = models.ForeignKey(
        'file.File',
        related_name="multicast_notifications",
        null=True,
        default=None,
        blank=True,
        on_delete=models.CASCADE
    )
    title = models.CharField(_('Notification title'), max_length=200)
    body = models.CharField(_('Notification title'), max_length=600, null=True)

    query_filter = JSONField()
    # sample query_filter can be found in utils/notification.py

    create_date = models.DateTimeField(default=timezone.now)

    class Meta:
        db_table = 'notification_multicast_notification'
        ordering = ['-create_date']

    @classmethod
    def create(cls, creator, title, body, query_filter, icon=None, image=None):
        mcn = cls(
            creator=creator,
            title=title,
            body=body,
            query_filter=query_filter,
            icon=icon,
            image=image
        )
        mcn.save()
        return mcn

    def send_notification(self):
        NotificationSender.SystemNotification(
            query_filter=self.query_filter,
            title=self.title,
            body=self.body
        )

    def __str__(self):
        return self.title
