from __future__ import absolute_import, unicode_literals
from celery import shared_task
from django.db import transaction

from apps.post.models import PostUserActivity
from apps.user.models import User


@shared_task
def announce_class_posts_to_new_student(klass_id, student_id):
    from apps.klass.models import Class

    klass = Class.objects.get(id=klass_id)
    student = User.objects.get(id=student_id)

    inc_student_parent_unread_count(klass, student)
    parent = student.parent

    with transaction.atomic():
        locked_student = User.objects.select_for_update().get(id=student.id)

        for post in klass.posts.all():
            if (not parent) or (not PostUserActivity.objects.filter(post=post, user=parent).exists()):
                if post.type == 'S':
                    locked_student.new_story_count += 1
                if post.type == 'A':
                    locked_student.new_announcement_count += 1

        locked_student.save()


def inc_student_parent_unread_count(klass, student):
    parent = student.parent
    if not parent:
        return

    for child in parent.childes.all():
        if child.id == student.id:
            continue

        if child.joined_classes.filter(id=klass.id).exists():
            return

    with transaction.atomic():
        locked_parent = User.objects.select_for_update().get(id=parent.id)
        locked_parent.new_story_count += klass.posts.filter(type='S').count()
        locked_parent.new_announcement_count += klass.posts.filter(type='A').count()
        locked_parent.save()
