from django.db import models
from django.utils import timezone
from django.utils.translation import ugettext_lazy as _

from apps.klass.models import Class
from apps.user.models import User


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
    )

    @property
    def member_count(self):
        return self.members.count()

    def __str__(self):
        return self.title


class GroupMembership(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    group = models.ForeignKey(Group, on_delete=models.CASCADE)

    joined_date = models.DateTimeField(default=timezone.now)
