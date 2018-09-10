from django.core.management.base import BaseCommand
from django.db import transaction

from apps.content.models import Content
from apps.conversation.models import ConversationMembers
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
                user.new_message_count_for_mother = 0
                user.new_message_count_for_father = 0

                user.new_story_count_for_father = 0
                user.new_story_count_for_mother = 0

                user.new_announcement_count_for_father = 0
                user.new_announcement_count_for_mother = 0

                user.new_content_count = 0

                user.save()
            print('- Set all unread count to 0')

            # reset unread-counts of students for conversations
            for user in User.objects.select_for_update().filter(is_student=True):

                for conversation in user.conversations.all().exclude(klass=None):
                    if user.mother:
                        for conv_membership in ConversationMembers.objects.filter(conversation=conversation,
                                                                                  user_id=user.mother_id):
                            user.new_message_count_for_mother += conv_membership.unread_count
                    else:
                        user.new_message_count_for_mother += conversation.messages.filter(
                            is_system_message=False).count()

                    if user.father:
                        for conv_membership in ConversationMembers.objects.filter(conversation=conversation,
                                                                                  user_id=user.father_id):
                            user.new_message_count_for_father += conv_membership.unread_count
                    else:
                        user.new_message_count_for_father += conversation.messages.filter(
                            is_system_message=False).count()

                user.save()

            # reset unread-counts of classes for conversations
            for klass in Class.objects.all():
                for conversation in klass.conversations.all():
                    for conv_membership in ConversationMembers.objects.filter(conversation=conversation,
                                                                              user_id=klass.owner_id):
                        klass.new_message_count += conv_membership.unread_count

                klass.save()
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
                    else:
                        student.new_story_count_for_mother += klass.posts.filter(type='S').count()
                        student.new_announcement_count_for_mother += klass.posts.filter(type='A').count()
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
                    else:
                        student.new_story_count_for_father += klass.posts.filter(type='S').count()
                        student.new_announcement_count_for_father += klass.posts.filter(type='A').count()
                        student.save()

            print("- Reset unread-counts for student's new posts")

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
