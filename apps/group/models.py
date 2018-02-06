from django.db import models
from django.utils import timezone
from django.utils.translation import ugettext_lazy as _

from apps.badge.models import GroupBadge
from apps.klass.models import Class
from apps.user.models import User
from utils import exc


class Group(models.Model):
    title = models.CharField(
        _('Group tile'),
        max_length=100
    )
    create_date = models.DateTimeField(default=timezone.now)
    klass = models.ForeignKey(
        Class,
        on_delete=models.CASCADE,
        related_name='groups',
    )
    creator = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='owned_groups',
    )
    members = models.ManyToManyField(
        User,
        through='GroupMembership',
        blank=True,
        related_name='joined_groups'
    )

    @property
    def member_count(self):
        return self.members.count()

    @property
    def recent_members(self):
        return self.members.all().reverse()[:3]

    @property
    def badges_by_count(self):
        return GroupBadge.get_badge_count(group_id=self.id)

    @property
    def taken_badges_count(self):
        return GroupBadge.objects.filter(group_id=self.id).count()


    @classmethod
    def create(cls, title, klass, creator, new_members=None):
        group = cls(
            title=title,
            klass=klass,
            creator=creator,
        )
        group.save()
        return group

    def remove_member(self, user):
        try:
            group_membership = GroupMembership.objects.get(group=self, user=user)
        except GroupMembership.DoesNotExist:
            raise exc.MemberNotFoundException

        group_membership.delete()

    def add_member(self, user):
        if not self.members.filter(id=user.id).exists():
            GroupMembership.create(user, self)

        if not self.klass.students.filter(id=user.id).exists():
            raise exc.StudentIsNotInClassException

    def __str__(self):
        return self.title


class GroupMembership(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    group = models.ForeignKey(Group, on_delete=models.CASCADE)

    joined_date = models.DateTimeField(default=timezone.now)

    class Meta:
        db_table = 'group_group_membership'
        ordering = ['-joined_date']

    @classmethod
    def create(cls, user, group):
        group_membership = cls(
            user=user,
            group=group,
        )
        group_membership.save()
        return group_membership
