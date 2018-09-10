from datetime import timedelta

from django.db import models
from django.db.models import Q
from django.utils.translation import ugettext_lazy as _
from django.utils import timezone

from apps.content.tasks import announce_new_content_to_users
from apps.file.models import File
from apps.notification.sender import NotificationSender
from apps.post.models import Post
from apps.user.models import User
from apps.user.permissions import ViewContentPermission
from utils import exc

AUDIENCE_CHOICES = (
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
audience_value = {
    'A': 'all',
    'T': 'teacher',
    'P': 'parent'
}
CONTENT_DEFAULT_ICON = "https://storage.backtory.com/hamclassy/public/b6770741-5f98-406f-b969-6a30b0f13e2c.png"
CONTENT_DEFAULT_COVER = "https://storage.backtory.com/hamclassy/public/b6770741-5f98-406f-b969-6a30b0f13e2c.png"


def limit_files_choices():
    return {
        # 'create_date__gt': timezone.now() - timedelta(hours=15),
        'is_public': True
    }


class Content(models.Model):
    type = models.CharField(max_length=2, choices=CONTENT_TYPE_CHOICES)
    link = models.CharField(max_length=120, null=True, default=None, blank=True)
    icon = models.CharField(max_length=120, null=True, default=CONTENT_DEFAULT_ICON, blank=True)
    cover_file = models.ForeignKey(
        File,
        blank=True,
        null=True,
        limit_choices_to=limit_files_choices(),
        related_name='+',
        default=CONTENT_DEFAULT_COVER,
        on_delete=models.SET_DEFAULT,
    )

    title = models.CharField(
        _("Content title"),
        max_length=100,
        blank=True,
        default=None,
        null=True
    )
    description = models.TextField(
        _("Content description"),
        blank=True,
    )

    files = models.ManyToManyField(
        File,
        blank=True,
        limit_choices_to=limit_files_choices()
    )

    audience = models.CharField(
        _("جه کسانی این محتوا را دریافت میکنند؟"),
        max_length=1,
        null=True,
        choices=AUDIENCE_CHOICES,
        default=None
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
    def cover(self):
        if self.cover_file:
            return self.cover_file.link

        if self.files.count() > 0:
            return self.files.first().link

        return CONTENT_DEFAULT_COVER

    @property
    def description_summery(self):
        # TODO : decide to whether delete html tags or not.
        if self.type == 'WV':
            return '....'
        return self.description[:35]

    def add_seen_user(self, user):
        if not self.seen_users.filter(id=user.id).exists():
            self.seen_users.add(user)

            if ViewContentPermission.has_perm(user, self):
                user.new_content_count -= 1
                user.save()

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
            audience_type=audience_value[self.audience]
        )

    def save(self, *args, **kwargs):
        if not self.pk:
            super(Content, self).save(*args, **kwargs)

            self.send_notification()
            announce_new_content_to_users(content_id=self.id)

        super(Content, self).save(*args, **kwargs)

    @classmethod
    def get_users_contents(cls, user):
        query = Q(audience='A')

        if user.is_teacher:
            query.add(Q(audience='T'), Q.OR)
        if user.is_parent:
            query.add(Q(audience='P'), Q.OR)

        return Content.objects.filter(query)

    class Meta:
        ordering = ['-create_date']
