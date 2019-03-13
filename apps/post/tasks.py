from __future__ import absolute_import, unicode_literals
from celery import shared_task
from django.db import transaction

from apps.notification.sender import NotificationSender
from apps.user.models import User


@shared_task
def announce_new_post_to_audience(post_id):
    from apps.post.models import Post
    post = Post.objects.get(id=post_id)

    announce_new_post_to_students(post)
    send_notification_for_new_post(post)


def send_notification_for_new_post(post):
    klass = post.klass

    title = "داستان جدید از کلاس {class_caption}".format(class_caption=klass.caption)
    if post.type == 'A':
        title = "پوشه جدید از کلاس {class_caption}".format(class_caption=klass.caption)

    body = post.description[:100] + "..."

    receivers_id = []
    for student in klass.students.all():
        if student.mother_id:
            receivers_id.append(student.mother_id)
        if student.father_id:
            receivers_id.append(student.father_id)

    if post.type == 'S':
        NotificationSender.StoryNotification(post.id, post.klass_id, title, body, receivers_id)
    elif post.type == 'A':
        NotificationSender.AnnouncementNotification(post.id, post.klass_id, title, body, receivers_id)


def announce_new_post_to_students(post):
    klass = post.klass

    for student in klass.students.all():
        with transaction.atomic():
            locked_student = User.objects.select_for_update().get(id=student.id)
            if post.type == 'S':
                locked_student.new_story_count_for_mother += 1
                locked_student.new_story_count_for_father += 1
            if post.type == 'A':
                locked_student.new_announcement_count_for_mother += 1
                locked_student.new_announcement_count_for_father += 1

            locked_student.save()


@shared_task
def reduce_post_unread_count(post_id, user_id):
    from apps.post.models import Post

    post = Post.objects.get(id=post_id)
    user = User.objects.get(id=user_id)

    klass_id = post.klass_id

    for child in user.childes.all():
        if child.joined_classes.filter(id=klass_id).exists():
            with transaction.atomic():
                locked_child = User.objects.select_for_update().get(id=child.id)
                is_his_mother = locked_child.mother_id == user_id

                if post.type == 'S':
                    locked_child.new_story_count_for_mother -= 1 if is_his_mother else 0
                    locked_child.new_story_count_for_father -= 1 if (not is_his_mother) else 0
                if post.type == 'A':
                    locked_child.new_announcement_count_for_mother -= 1 if is_his_mother else 0
                    locked_child.new_announcement_count_for_father -= 1 if (not is_his_mother) else 0

                locked_child.save()


@shared_task
def see_posts(post_ids, user_id):
    user = User.objects.get(id=user_id)

    from apps.post.models import Post
    from apps.user.permissions import SeePostPermission

    for post_id in post_ids:
        try:
            post = Post.objects.get(id=int(post_id))
            if SeePostPermission.has_perm(post=post, user=user):
                post.see(user)
        except Post.DoesNotExist:
            pass
