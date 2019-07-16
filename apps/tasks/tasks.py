from __future__ import absolute_import, unicode_literals

from apps.tasks.models import Task, TaskStudent

import logging

from celery import shared_task

from rest_framework.generics import get_object_or_404

logger = logging.getLogger('notification')


@shared_task
def when_task_expiration(task_id):
    task = Task.objects.get(id=task_id)
    if not task.task_expired:
        task.send_notification_expiration()
    logger.info(
        'when_task_expiration_log : with id {id}'.format(id=task_id),
        exc_info=False,
        extra=dict(
            task_id=task_id,
        )
    )


@shared_task
def update_students_done_count(task_id):

    logger.info(
        'update_students_done_count_log : with id {id}'.format(id=task_id),
        exc_info=False,
        extra=dict(
            task_id=task_id,
        )
    )
    task_students = TaskStudent.objects.filter(task_id=task_id)
    students_done_count = 0
    for task_student in task_students:
        if task_student.student_task_status:
            students_done_count += 1
    task = get_object_or_404(Task, id=task_id)
    task.students_done_count = students_done_count
    task.save()

