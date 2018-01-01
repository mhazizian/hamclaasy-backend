from django.db import models
from django.utils import timezone
from django.utils.translation import ugettext_lazy as _

from apps.klass.models import Class
from apps.user.models import User


class Badge(models.Model):
    title = models.CharField(
        _('Badge tile'),
        max_length=100
    )
    create_date = models.DateTimeField(default=timezone.now)
    # pic = models.CharField()

    creator = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='created_badges',
    )
    klass = models.ForeignKey(
        Class,
        on_delete=models.CASCADE,
        related_name='badges',
    )
    users = models.ManyToManyField(
        User,
        through='UserBadge',
        through_fields=('badge', 'user'),
        blank=True,
    )

    def assign_to_group(self, group, assigner):
        for user in group.members.all():
            self.__assign_badge_to_user(user, assigner, group)

    def assign_to_user(self, user, assigner, group=None):
        self.__assign_badge_to_user(user, assigner, group)

    def __assign_badge_to_user(self, user, assigner, group=None):
        UserBadge.create(user, self, assigner, group)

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
        on_delete=models.CASCADE,
        related_name='assigned_badges',
    )
    klass = models.ForeignKey(
        Class,
        on_delete=models.CASCADE,
        related_name='assigned_badges',
    )
    group = models.ForeignKey(
        'group.Group',
        on_delete=models.CASCADE,
        related_name='badges',
        null=True,
        default=None
    )
    assign_date = models.DateTimeField(default=timezone.now)

    @property
    def via_group(self):
        if self.group:
            return True
        return False

    @classmethod
    def create(cls, user, badge, assigner, group=None):
        obj = cls(
            user=user,
            badge=badge,
            klass=badge.klass,
            assigner=assigner,
            group=group,
        )
        obj.save()
        return obj
