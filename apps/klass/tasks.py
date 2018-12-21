from __future__ import absolute_import, unicode_literals
from celery import shared_task
from django.db import transaction

from apps.post.models import PostUserActivity
from apps.user.models import User


# TODO : whether add this function to celery or not,
# maybe before completion of function, parents have visited some post and unread_counts get invalid value
@shared_task
def announce_class_posts_to_new_student(klass_id, student_id):
    from apps.klass.models import Class

    klass = Class.objects.get(id=klass_id)
    student = User.objects.get(id=student_id)

    mother = student.mother
    father = student.father

    with transaction.atomic():
        locked_student = User.objects.select_for_update().get(id=student.id)
        if mother:
            for post in klass.posts.all():
                if not PostUserActivity.objects.filter(post=post, user=mother).exists():
                    if post.type == 'S':
                        locked_student.new_story_count_for_mother += 1
                    if post.type == 'A':
                        locked_student.new_announcement_count_for_mother += 1

        if father:
            for post in klass.posts.all():
                if not PostUserActivity.objects.filter(post=post, user=father).exists():
                    if post.type == 'S':
                        locked_student.new_story_count_for_father += 1
                    if post.type == 'A':
                        locked_student.new_announcement_count_for_father += 1

        locked_student.save()
