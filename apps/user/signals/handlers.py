from ..signals import new_user
from django.dispatch import receiver


# @receiver(new_user)
# def new_user_config(sender, user=None, is_created=True, **kwargs):
#     if not user:
#         return
#
#     if is_created and UserInvitations.objects.filter(invited_mobile=user.mobile).exists():
#         UserInvitations.objects.get(invited_mobile=user.mobile).apply_score()
