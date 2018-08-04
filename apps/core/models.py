from django.utils import timezone
from django.db import models
from datetime import timedelta

from utils import exc

BAN_UNTIL_DATE_GAPS = {
    5: 30,
    10: 2 * 60,
    15: 20 * 60,
    20: 2 * 60 * 60,
    25: 5 * 60 * 60,
    30: 1 * 24 * 60 * 60,
    35: 3 * 24 * 60 * 60,
}


class FAQ(models.Model):
    question = models.TextField()
    answer = models.TextField()
    order = models.IntegerField(db_index=True)
    create_date = models.DateTimeField(default=timezone.now)


class BanAccessToModel(models.Model):
    ban_access_wrong_attempts = models.IntegerField(default=0)
    ban_access_ban_until_date = models.DateTimeField(null=True, default=None)

    def has_access(self, raise_exception=True):
        has_access = (not self.ban_access_ban_until_date) or (timezone.now() > self.ban_access_ban_until_date)

        if (not has_access) and raise_exception:
            raise exc.TooManyAttemptsException
        return has_access

    def access_denied(self):
        self.ban_access_wrong_attempts += 1
        if (self.ban_access_wrong_attempts > 1) and self.ban_access_wrong_attempts % 5 == 0:
            ban_gap = BAN_UNTIL_DATE_GAPS[min(self.ban_access_wrong_attempts, 35)]

            self.ban_access_ban_until_date = timezone.now() + timedelta(seconds=ban_gap)

        self.save()

    def access_approved(self):
        if self.ban_access_wrong_attempts > 0:
            self.ban_access_wrong_attempts = 0
            self.ban_access_ban_until_date = None
            self.save()

    class Meta:
        abstract = True
