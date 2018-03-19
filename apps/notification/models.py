from django.db import models
from django.contrib.postgres.fields import JSONField
from django.utils import timezone
from django.utils.translation import ugettext_lazy as _

from apps.notification.tasks import send_multicast_notification
from apps.user.models import User


class MulticastNotification(models.Model):
    creator = models.ForeignKey(User)
    icon = models.ForeignKey('file.File', null=True, default=None, blank=True)
    image = models.ForeignKey(
        'file.File',
        related_name="multicast_notifications",
        null=True,
        default=None,
        blank=True
    )
    title = models.CharField(_('Notification title'), max_length=200)
    body = models.CharField(_('Notification title'), max_length=600, null=True)
    query_filter = JSONField()
    '''
    sample_filter = {
        "all": False,
        "contacts": {
            "type" : "parent"
            "gender__male": True,
            "gender__female": True,
        },
        "classes": {
            "grade": "E2",
            "gender" : "all"
        },
        "school": {
            "name": "سراج" # '' for all schools
        }
    }
    '''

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
        send_multicast_notification(self.id)

    def __str__(self):
        return self.title
