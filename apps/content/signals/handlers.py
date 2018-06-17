from apps.content.models import Content
from apps.user.signals import new_user
from django.dispatch import receiver


@receiver(new_user)
def set_unread_content_count(sender, user=None, is_created=True, **kwargs):
    if (not user) or (not is_created):
        return

    user.new_content_count = Content.get_users_contents(user).count()
    user.save()
