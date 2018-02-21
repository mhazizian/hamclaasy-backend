from __future__ import absolute_import, unicode_literals
from celery import shared_task
from fcm_django.models import FCMDevice


@shared_task
def announce_new_post_to_audience(post):
    klass = post.klass

    parents = []
    for student in klass.students.all():
        if student.parent and not (student.parent in parents):
            parents.append(student.parent)

    for parent in parents:
        if post.type == 'S':
            parent.new_story_count += 1
        if post.type == 'A':
            parent.new_announcement_count += 1

        parent.save()
