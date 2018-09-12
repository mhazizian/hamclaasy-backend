from django.db import transaction, models
from django.utils import timezone
from django.core import validators
from django.utils.translation import ugettext_lazy as _

from apps.user.models import User
from utils import exc

INVITED_USER_SCORE_INC = 100
INVITER_SCORE_INC = 150


class UserInvitations(models.Model):
    """User Invitations Table"""
    inviter = models.ForeignKey(User, on_delete=models.CASCADE)
    invited_mobile = models.CharField(
        "registered mobile number",
        unique=True,
        db_index=True,
        max_length=12,
        validators=[validators.MinLengthValidator(12)],
    )
    # is_active = models.BooleanField(default=True)
    create_date = models.DateTimeField(_('create date'), default=timezone.now)

    def apply_score(self):
        # if self.is_active:

        with transaction.atomic():
            locked_inviter = User.objects.select_for_update().get(id=self.inviter_id)
            locked_inviter.score += INVITER_SCORE_INC
            locked_inviter.save()

        User.objects.filter(username=self.invited_mobile).update(score=INVITED_USER_SCORE_INC)

        # TODO : send notification to inviter.

        self.delete()
        # self.is_active = False
        # self.save()

    @classmethod
    def create(cls, user, mobile_number):
        if User.objects.filter(mobile=mobile_number).exists():
            raise exc.MobileAlreadyTakenException

        if cls.objects.filter(invited_mobile=mobile_number).exists():
            raise exc.MobileAlreadyTakenException

        user_invitations = cls(
            inviter=user,
            invited_mobile=mobile_number
        )
        user_invitations.save()

        return user_invitations
