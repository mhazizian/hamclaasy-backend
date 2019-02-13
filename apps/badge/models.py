from django.db import models
from django.db.models import Count
from django.utils import timezone
from django.utils.translation import ugettext_lazy as _

from apps.badge.managers import BadgeManager
from apps.file.models import File
from apps.file.public_files import badge_images
from apps.notification.sender import NotificationSender
from apps.user.models import User


class Badge(models.Model):
    title = models.CharField(
        _('Badge tile'),
        max_length=100
    )
    create_date = models.DateTimeField(default=timezone.now)
    image = models.ForeignKey(File, null=True, on_delete=models.SET_NULL)

    creator = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='created_badges',
    )
    klass = models.ForeignKey(
        'klass.Class',
        on_delete=models.CASCADE,
        related_name='badges',
        db_index=True,
    )
    users = models.ManyToManyField(
        User,
        through='UserBadge',
        through_fields=('badge', 'user'),
        blank=True,
    )

    objects = BadgeManager()

    @property
    def image_link(self):
        return self.image.link

    def assign_to_group(self, group, assigner):
        now = timezone.now()
        for user in group.members.all():
            self.__assign_badge_to_user(user, assigner, group, now)

        return GroupBadge.create(self, assigner, group, now)

    def assign_to_user(self, user, assigner, group=None):
        return self.__assign_badge_to_user(user=user, assigner=assigner, group=group)

    def __assign_badge_to_user(self, user, assigner, group=None, assign_date=None):
        res = UserBadge.create(user=user, badge=self, assigner=assigner,
                               group=group, assign_date=assign_date)

        # send notification
        # TODO : move sending notification to Celery!
        receivers = []
        if user.mother:
            receivers.append(user.mother)
        if user.father:
            receivers.append(user.father)

        NotificationSender.BadgeNotification(user, self, receivers)
        return res

    @classmethod
    def init_klass(cls, klass):
        for item in badge_images:
            if 'title' in item:
                image = File.objects.get(uuid=item['uuid'])
                badge = cls(
                    title=item['title'],
                    image=image,
                    klass=klass,
                    creator=klass.owner,
                    create_date=klass.create_date
                )
                badge.save()

    def __str__(self):
        return (self.title or '') + " " + (self.klass.title or '')


class UserBadge(models.Model):
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='taken_badges',
    )
    badge = models.ForeignKey(
        Badge,
        on_delete=models.CASCADE,
        related_name='assigned_badges',
    )
    assigner = models.ForeignKey(
        User,
        # TODO: What if a co-teacher of a class deletes his/her account.
        #       should still badges assigned by him/her be deleted?
        #
        # After updating branch master with co-teacher feature,
        # we should update this model (on_delete field) and then
        # update the database!
        #
        on_delete=models.CASCADE,
        related_name='assigned_badges',
    )
    klass = models.ForeignKey(
        'klass.Class',
        on_delete=models.CASCADE,
        related_name='assigned_badges',
    )
    group = models.ForeignKey(
        'group.Group',
        on_delete=models.CASCADE,
        related_name='badge_instances',
        null=True,
        default=None
    )
    assign_date = models.DateTimeField(default=timezone.now)

    class Meta:
        indexes = [
            models.Index(fields=['user', 'klass']),
            models.Index(fields=['user']),
        ]
        db_table = 'badge_user_badge'

    @property
    def via_group(self):
        if self.group:
            return True
        return False

    @classmethod
    def create(cls, user, badge, assigner, group=None, assign_date=None):
        obj = cls(
            user=user,
            badge=badge,
            klass=badge.klass,
            assigner=assigner,
            group=group,
            assign_date=(assign_date or timezone.now())
        )
        obj.save()
        return obj

    @classmethod
    def get_badge_count(cls, klass_id, student_id):
        return cls.objects.filter(klass_id=klass_id, user_id=student_id) \
            .values('badge_id') \
            .annotate(count=Count('badge_id'))

    @classmethod
    def get_child_badge_count(cls, child_id):
        # TODO: this function is deprecated.
        return cls.objects.filter(user_id=child_id) \
            .values('badge_id') \
            .annotate(count=Count('badge_id'))

    @classmethod
    def get_child_badge_count_new(cls, child_id):
        # TODO: this function is deprecated.
        return cls.objects.filter(user_id=child_id) \
            .values('badge') \
            .annotate(count=Count('badge_id'))


class GroupBadge(models.Model):
    badge = models.ForeignKey(
        Badge,
        on_delete=models.CASCADE,
        related_name='group_assigned_badges',
    )
    assigner = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='group_assigned_badges',
    )
    group = models.ForeignKey(
        'group.Group',
        on_delete=models.CASCADE,
        related_name='badges',
        null=True,
        default=None
    )
    assign_date = models.DateTimeField(default=timezone.now)

    class Meta:
        db_table = 'badge_group_badge'

    @classmethod
    def create(cls, badge, assigner, group, assign_date=None):
        obj = cls(
            badge=badge,
            assigner=assigner,
            group=group,
            assign_date=(assign_date or timezone.now())
        )
        obj.save()
        return obj

    @classmethod
    def get_badge_count(cls, group_id, ):
        return cls.objects.filter(group_id=group_id) \
            .values('badge_id') \
            .annotate(count=Count('badge_id'))
