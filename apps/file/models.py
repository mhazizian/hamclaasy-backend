from django.db import models
from django.utils import timezone
from django.utils.translation import ugettext_lazy as _
from django.contrib.postgres.fields import JSONField

from utils import exc


def get_empty_dic():
    return {}


class File(models.Model):
    orig_name = models.CharField(_('Original Name'), max_length=255)
    uuid = models.CharField(_('uuid'), unique=True, max_length=36)
    md5sum = models.CharField(_('md5sum'), max_length=32, null=True)
    filesize = models.PositiveIntegerField(_('Filesize'), null=True)
    link = models.CharField(_('link'), max_length=1000)
    meta = JSONField(default=get_empty_dic)
    creator = models.ForeignKey(
        'user.User',
        on_delete=models.SET_DEFAULT,
        related_name='files',
        null=True,
        default=None
    )
    klass = models.ForeignKey(
        'klass.Class',
        on_delete=models.SET_DEFAULT,
        related_name='files',
        null=True,
        default=None
    )
    conversation = models.ForeignKey(
        'conversation.Conversation',
        on_delete=models.SET_DEFAULT,
        related_name='files',
        null=True,
        default=None
    )
    is_public = models.BooleanField(default=False)
    is_optimized = models.BooleanField(default=False)
    create_date = models.DateTimeField(default=timezone.now)

    def delete(self, **kwargs):
        # TODO: delete file from backtory
        if self.is_public:
            return
        super(File, self).delete()

    def __str__(self):
        return self.orig_name

    def __unicode__(self):
        return self.link

    @classmethod
    def get_by_uuid(cls, uuid):
        try:
            file = File.objects.get(uuid=uuid)
        except File.DoesNotExist:
            raise exc.FileNotFoundException

        return file

    class Meta:
        ordering = ['-create_date']
