from django.core.management.base import BaseCommand
from django.db import transaction

from apps.content.models import Content
from apps.conversation.models import ConversationMembers
from apps.klass.models import Class
from apps.post.models import PostUserActivity, Post
from apps.user.models import User
from apps.user.permissions import ViewContentPermission


class Command(BaseCommand):
    help = "Reset all unread counts"

    def reset_conversation_unread_count_on_students(self):
        for student in User.objects.select_for_update().filter(is_student=True):
            student.new_message_count_for_mother = 0
            student.new_message_count_for_father = 0

            for conversation in student.conversations.all().exclude(klass=None).exclude(klass__is_test_class=False):
                if student.mother:
                    for conv_membership in ConversationMembers.objects.filter(conversation=conversation,
                                                                              user_id=student.mother_id):
                        student.new_message_count_for_mother += conv_membership.unread_count
                else:
                    student.new_message_count_for_mother += conversation.messages.filter(
                        is_system_message=False).count()

                if student.father:
                    for conv_membership in ConversationMembers.objects.filter(conversation=conversation,
                                                                              user_id=student.father_id):
                        student.new_message_count_for_father += conv_membership.unread_count
                else:
                    student.new_message_count_for_father += conversation.messages.filter(
                        is_system_message=False).count()

            student.save()
        print('- Reset unread-counts for conversations on students.')

    def reset_conversation_unread_count_on_classes(self):
        for klass in Class.objects.select_for_update().all():
            klass.new_message_count = 0

            for conversation in klass.conversations.all():
                for conv_membership in ConversationMembers.objects.filter(conversation=conversation,
                                                                          user_id=klass.owner_id):
                    klass.new_message_count += conv_membership.unread_count

            klass.save()

        print('- Reset unread-counts for conversations on classes.')

    def reset_posts_unread_count(self):
        for student in User.objects.select_for_update().filter(is_student=True):
            student.new_story_count_for_father = 0
            student.new_story_count_for_mother = 0

            student.new_announcement_count_for_father = 0
            student.new_announcement_count_for_mother = 0

            for post in Post.objects.filter(klass__in=student.joined_classes.filter(is_test_class=False)):
                mother = student.mother
                father = student.father

                if (not mother) or \
                        (not PostUserActivity.objects.filter(post=post, user=mother).exists()):
                    if post.type == 'S':
                        student.new_story_count_for_mother += 1
                    if post.type == 'A':
                        student.new_announcement_count_for_mother += 1

                if (not father) or \
                        (not PostUserActivity.objects.filter(post=post, user=father).exists()):
                    if post.type == 'S':
                        student.new_story_count_for_father += 1
                    if post.type == 'A':
                        student.new_announcement_count_for_father += 1

            student.save()

        print("- Reset unread-counts for student's new posts")

    def reset_contents_unread_count(self):
        for user in User.objects.select_for_update().filter(is_student=False):
            user.new_content_count = 0

            for content in Content.objects.all():
                if ViewContentPermission.has_perm(user, content) and \
                        (not content.seen_users.filter(id=user.id).exists()):
                    user.new_content_count += 1

            user.save()
        print('- Reset unread-counts for contents')

    def handle(self, *args, **options):
        with transaction.atomic():
            self.reset_conversation_unread_count_on_students()
            self.reset_conversation_unread_count_on_classes()
            self.reset_posts_unread_count()
            self.reset_contents_unread_count()

        print('- Reset all notification count Successful')
