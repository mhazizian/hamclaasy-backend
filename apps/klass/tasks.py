from __future__ import absolute_import, unicode_literals
from celery import shared_task

from apps.post.models import PostUserActivity


@shared_task
def announce_class_posts_to_new_student(klass, student):
    inc_student_parent_unread_count(klass, student)
    parent = student.parent

    for post in klass.posts.all():
        if (not parent) or (not PostUserActivity.objects.filter(post=post, user=parent).exists()):
            if post.type == 'S':
                student.new_story_count += 1
            if post.type == 'A':
                student.new_announcement_count += 1
    student.save()


def inc_student_parent_unread_count(klass, student):
    parent = student.parent
    if not parent:
        return

    for child in parent.childes.all():
        if child.id == student.id:
            continue

        if child.joined_classes.filter(id=klass.id).exists():
            return

    parent.new_story_count += klass.posts.filter(type='S').count()
    parent.new_announcement_count += klass.posts.filter(type='A').count()
    parent.save()
