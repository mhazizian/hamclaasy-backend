from __future__ import absolute_import, unicode_literals
from celery import shared_task


@shared_task
def announce_new_post_to_audience(post):
    announce_new_post_to_parents(post)
    announce_new_post_to_students(post)


def announce_new_post_to_parents(post):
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


def announce_new_post_to_students(post):
    klass = post.klass

    for student in klass.students.all():
        if post.type == 'S':
            student.new_story_count += 1
        if post.type == 'A':
            student.new_announcement_count += 1

        student.save()


@shared_task
def reduce_post_unread_count(post, user):
    klass_id = post.klass_id

    if post.type == 'S':
        user.new_story_count -= 1
    if post.type == 'A':
        user.new_announcement_count -= 1
    user.save()

    for child in user.childes.all():
        if child.joined_classes.filter(id=klass_id).exists():
            if post.type == 'S':
                child.new_story_count -= 1
            if post.type == 'A':
                child.new_announcement_count -= 1
            child.save()


@shared_task
def see_posts(post_ids, user):
    # TODO : log result of task
    from apps.post.models import Post
    from apps.user.permissions import SeePostPermission

    for post_id in post_ids:
        try:
            post = Post.objects.get(id=int(post_id))
            if SeePostPermission.has_perm(post=post, user=user):
                post.see(user)
        except Post.DoesNotExist:
            pass
