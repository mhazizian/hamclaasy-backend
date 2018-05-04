from datetime import timedelta

from django.db import models
from django.utils.translation import ugettext_lazy as _
from django.utils import timezone

from apps.file.models import File
from apps.notification.sender import NotificationSender
from apps.post.models import Post
from apps.user.models import User
from utils import exc

NOTIFICATION_AUDIENCE_CHOICES = (
    ('A', 'to all users'),
    ('T', 'to Teachers'),
    ('P', 'to Parents'),
)
CONTENT_TYPE_CHOICES = (
    ('WV', 'WebView'),
    ('SS', 'shareable story'),
    ('NS', 'non shareable story'),
    ('SA', 'shareable announcement'),
    ('NA', 'non shareable announcement'),
)
notification_audience_value = {
    'A': 'all',
    'T': 'teacher',
    'P': 'parent'
}


def limit_files_choices():
    return {
        'create_date__gt': timezone.now() - timedelta(hours=15),
        'is_public': True
    }


class Content(models.Model):
    type = models.CharField(max_length=2, choices=CONTENT_TYPE_CHOICES)
    link = models.CharField(max_length=70, null=True, default=None, blank=True)

    title = models.CharField(
        _("Content title"),
        max_length=100,
        blank=True,
        default=None,
        null=True
    )
    description = models.TextField(
        _("Content description"),
        max_length=1500,
        blank=True,
    )

    files = models.ManyToManyField(
        File,
        blank=True,
        limit_choices_to=limit_files_choices()
    )

    visited_count = models.PositiveIntegerField(default=0)
    seen_users = models.ManyToManyField(User, blank=True)

    create_date = models.DateTimeField(default=timezone.now)

    # Parameters related to Sending notification:

    has_notification = models.BooleanField(
        _("Whether send notification for this content or not"),
        default=False
    )
    notification_title = models.CharField(
        _("Content notification title"),
        max_length=100,
        null=True,
        default=None,
        blank=True
    )
    notification_body = models.CharField(
        _("Content notification body"),
        max_length=400,
        null=True,
        default=None,
        blank=True
    )
    notification_audience = models.CharField(
        max_length=1,
        null=True,
        choices=NOTIFICATION_AUDIENCE_CHOICES,
        default=None
    )

    @property
    def visited_count(self):
        return self.seen_users.count()

    @property
    def files_link(self):
        return [{
            'uuid': file.uuid,
            'link': file.link,
            'orig_name': file.orig_name,
            'meta': file.meta,
        } for file in self.files.all().order_by('id')]

    @property
    def description_summery(self):
        # TODO : decide to whether delete html tags or not.
        return self.description[:35]

    def add_seen_user(self, user):
        self.seen_users.add(user)

    def share_to_post(self, user, klass):
        if self.type in ['WV', 'NS', 'NA']:
            raise exc.NonShareableContentException

        Post.objects._create_post(
            title=self.title,
            description=self.description,
            type=('S' if self.type == 'SS' else 'A'),
            writer=user,
            klass=klass,
            files=self.files.all()
        )

    def send_notification(self):
        if not self.has_notification:
            return

        NotificationSender.ContentNotification(
            content_id=self.id,
            title=self.notification_title,
            body=self.notification_body,
            audience_type=notification_audience_value[self.notification_audience]
        )

    def save(self, *args, **kwargs):
        if not self.pk:
            super(Content, self).save(*args, **kwargs)
            self.send_notification()

            return

        super(Content, self).save(*args, **kwargs)

    class Meta:
        ordering = ['-create_date']
