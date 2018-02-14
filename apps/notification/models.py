from django.db import models
from django.contrib.postgres.fields import JSONField
from django.utils import timezone
from django.utils.translation import ugettext_lazy as _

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
    query_filter = JSONField()
    '''
    sample_filter = {
        "all": False,
        "contacts": {
            "teacher": False,
            "parent": True,
            "gender__male": True,
            "gender__female": True,
        },
        "classes": {
            "grade": "E2",
            "gender__male": True,
            "gender__female": True,
        },
        "school": {
            "name": "سراج"
        }
    }
    '''

    create_date = models.DateTimeField(default=timezone.now)

    class Meta:
        db_table = 'notification_multicast_notification'
        ordering = ['-create_date']

    @classmethod
    def create(cls, creator, title, query_filter, icon=None, image=None):
        mcn = cls(
            creator=creator,
            title=title,
            query_filter=query_filter,
            icon=icon,
            image=image
        )
        mcn.save()
        return mcn

    def __str__(self):
        return self.title
