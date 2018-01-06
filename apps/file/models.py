from django.db import models
from django.utils import timezone
from django.utils.translation import ugettext_lazy as _

from apps.user.models import User
from apps.klass.models import Class


class File(models.Model):
    orig_name = models.CharField(_('Original Name'), max_length=255)
    uuid = models.CharField(_('uuid'), unique=True, max_length=36)
    md5sum = models.CharField(_('md5sum'), max_length=32)
    filesize = models.PositiveIntegerField(_('Filesize'))
    link = models.CharField(_('link'), max_length=1000)
    creator = models.ForeignKey(
        User,
        on_delete=models.SET_DEFAULT,
        default='',
        related_name='files',
    )
    klass = models.ForeignKey(
        Class,
        on_delete=models.SET_DEFAULT,
        default='',
        related_name='files',
        null=True
    )
    is_public = models.BooleanField(default=False)
    create_date = models.DateTimeField(default=timezone.now)
