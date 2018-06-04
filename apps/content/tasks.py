from celery import shared_task
from django.db.models import F

from apps.user.models import User


@shared_task
def announce_new_content_to_users(content_id):
    from apps.content.models import Content

    content = Content.objects.get(id=content_id)

    filter_context = dict(is_student=False)
    if content.audience == 'T':
        filter_context['is_teacher'] = True
    if content.audience == 'P':
        filter_context['is_parent'] = True

    User.objects.filter(**filter_context).update(new_content_count=F('new_content_count') + 1)
