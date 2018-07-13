from django.core.management.base import BaseCommand
from django.db import transaction

from apps.content.models import Content
from apps.klass.models import Class
from apps.post.models import PostUserActivity
from apps.user.models import User
from apps.user.permissions import ViewContentPermission


class Command(BaseCommand):
    help = "Reset all unread counts"

    def reset_unread_count(self):

        # set all unread-counts to 0
        with transaction.atomic():

            for user in User.objects.select_for_update().all():
                user.new_parent_message_count = 0
                user.new_teacher_message_count = 0

                # user.new_story_count = 0
                user.new_story_count_for_father = 0
                user.new_story_count_for_mother = 0

                # user.new_announcement_count = 0
                user.new_announcement_count_for_father = 0
                user.new_announcement_count_for_mother = 0

                user.new_content_count = 0

                user.save()
            print('- Set all unread count to 0')

            # reset unread-counts for conversations
            for user in User.objects.select_for_update().all():
                for conv in user.conversations_as_teacher.all():
                    user.new_teacher_message_count += conv.teacher_unread_message_count
                for conv in user.conversations_as_parent.all():
                    user.new_parent_message_count += conv.parent_unread_message_count

                user.save()
            print('- Reset unread-counts for conversations')

            # reset unread-counts for students new posts
            for klass in Class.objects.all():
                for student in klass.students.all():
                    mother = student.mother
                    if mother:
                        for post in klass.posts.all():
                            if not PostUserActivity.objects.filter(post=post, user=mother).exists():
                                if post.type == 'S':
                                    student.new_story_count_for_mother += 1
                                if post.type == 'A':
                                    student.new_announcement_count_for_mother += 1
                        student.save()

                    father = student.father
                    if father:
                        for post in klass.posts.all():
                            if not PostUserActivity.objects.filter(post=post, user=father).exists():
                                if post.type == 'S':
                                    student.new_story_count_for_father += 1
                                if post.type == 'A':
                                    student.new_announcement_count_for_father += 1
                        student.save()
            print("- Reset unread-counts for student's new posts")

            # reset unread-counts for parents
            # for parent in User.objects.select_for_update().filter(is_parent=True):
            #     classes = []
            #     for child in parent.childes.all():
            #         for klass in child.joined_classes.all():
            #             if not (klass in classes):
            #                 classes.append(klass)
            #
            #     for klass in classes:
            #         for post in klass.posts.all():
            #             if not PostUserActivity.objects.filter(post=post, user=parent).exists():
            #                 if post.type == 'S':
            #                     parent.new_story_count += 1
            #                 if post.type == 'A':
            #                     parent.new_announcement_count += 1
            #
            #         parent.save()
            # print('- Reset unread-counts for parent\'s new posts')

            # reset unread-counts for contents
            for user in User.objects.filter(is_student=False):
                for content in Content.objects.all():
                    if ViewContentPermission.has_perm(user, content) and not content.seen_users.filter(
                            id=user.id).exists():
                        user.new_content_count += 1

                user.save()
            print('- Reset unread-counts for contents')

            print('- Reset all notification count Successful')

    def handle(self, *args, **options):
        self.reset_unread_count()
