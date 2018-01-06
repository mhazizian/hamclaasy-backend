from django.db import models
from django.db.models import Count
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
        now = timezone.now()
        for user in group.members.all():
            self.__assign_badge_to_user(user, assigner, group, now)

        return GroupBadge.create(self, assigner, group, now)

    def assign_to_user(self, user, assigner, group=None):
        return self.__assign_badge_to_user(user=user, assigner=assigner, group=group)

    def __assign_badge_to_user(self, user, assigner, group=None, assign_date=None):
        return UserBadge.create(user=user, badge=self, assigner=assigner, group=group, assign_date=assign_date)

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
        related_name='badge_instances',
        null=True,
        default=None
    )
    assign_date = models.DateTimeField(default=timezone.now)

    class Meta:
        indexes = [
            models.Index(fields=['user', 'klass']),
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
    def get_badge_count(cls, group_id,):
        return cls.objects.filter(group_id=group_id) \
            .values('badge_id') \
            .annotate(count=Count('badge_id'))
