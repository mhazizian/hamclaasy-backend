from __future__ import absolute_import, unicode_literals
import logging

from apps.tasks.models import Task
from celery import shared_task
from hamclassy.celery import app

logger = logging.getLogger('notification')


@shared_task
def when_task_expiration(task_id):
    task = Task.objects.get(id=task_id)
    if not task.task_expired:
        task.send_notification_expiration()
    logger.info(
        'task_log : with id {id}'.format(id=task_id),
        exc_info=False,
        extra=dict(
            task_id=task_id,
        )
    )
