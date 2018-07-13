from __future__ import absolute_import, unicode_literals
from celery import shared_task
from django.db import transaction
from apps.user.models import User


@shared_task
def announce_new_post_to_audience(post_id):
    from apps.post.models import Post
    post = Post.objects.get(id=post_id)

    announce_new_post_to_parents(post)
    announce_new_post_to_students(post)


def announce_new_post_to_parents(post):
    klass = post.klass

    parents = []
    for student in klass.students.all():
        if student.mother and not (student.mother in parents):
            parents.append(student.mother)

        if student.father and not (student.father in parents):
            parents.append(student.father)

    # for parent in parents:
    #     with transaction.atomic():
    #         locked_parent = User.objects.select_for_update().get(id=parent.id)
    #
    #         if post.type == 'S':
    #             locked_parent.new_story_count += 1
    #         if post.type == 'A':
    #             locked_parent.new_announcement_count += 1
    #
    #         locked_parent.save()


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

    # with transaction.atomic():
    #     locked_user = User.objects.select_for_update().get(id=user_id)
    #     if post.type == 'S':
    #         locked_user.new_story_count -= 1
    #     if post.type == 'A':
    #         locked_user.new_announcement_count -= 1
    #     locked_user.save()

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
