from django.db import models
from django.utils import timezone
from django.utils.translation import ugettext_lazy as _


class UserDevice(models.Model):
    user = models.ForeignKey('user.User')
    device_id = models.CharField(_('Device Id'), max_length=4096, unique=True)
    device_name = models.CharField(_('Device Name'), max_length=100)
    fcm_token = models.CharField(_('FCM Token'), max_length=200, unique=True)
    update_date = models.DateTimeField(default=timezone.now)

    class Meta:
        db_table = 'notification_user_device'

    def __str__(self):
        return self.fcm_token
