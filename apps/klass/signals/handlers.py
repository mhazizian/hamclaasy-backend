import random

from apps.conversation.models import Conversation, Message, ConversationMembers
from apps.klass.signals import student_info_updated
from apps.post.models import Post
from apps.user.signals import new_user
from django.dispatch import receiver

from apps.group.models import Group
from apps.user.models import User
from apps.klass.models import Class, ClassStudentMembership, ClassJoinMethod
from apps.klass.class_test_info import class_test_students, class_test_info, class_test_image, class_test_groups, \
    class_test_posts, class_test_messages


@receiver(new_user)
def create_test_class(sender, user=None, is_created=True, **kwargs):
    if not user:
        return

    if user.is_teacher and (not user.owned_classes.filter(is_test_class=True).exists()):

        # Create Test Class
        klass = Class.objects.create(
            owner=user,
            image_uuid=random.choice([obj['uuid'] for obj in class_test_image]),
            **class_test_info
        )

        # Add test student to created class
        for student_info in class_test_students:
            student = User.objects.get(username=student_info['username'])
            ClassStudentMembership.objects.create(
                student=student,
                klass=klass,
                join_method=ClassJoinMethod.BY_TEACHER.value,
                announce_posts_to_new_student=False
            )

            conversation = Conversation.objects.get(klass=klass, student=student)
            ConversationMembers.objects.create(
                conversation=conversation,
                user=student.mother
            )
            ConversationMembers.objects.create(
                conversation=conversation,
                user=student.father
            )

        # Create groups in test class
        for group_data in class_test_groups:
            group = Group.create(group_data['title'], klass, user)
            students = User.objects.filter(username__in=group_data['members_username'])
            for student in students:
                group.add_member(student)

        # Create posts in test class
        for post_data in class_test_posts:
            Post.objects.create(
                writer=user,
                klass=klass,
                type=post_data['type'],
                files_uuid=post_data['files'],
                description=post_data['description'],
                announce_to_audience=False,
            )

        # Create Conversations and their messages for test class
        for message_data in class_test_messages:
            if message_data['type'] == 'group_message':
                students_id = [student.id for student in
                               User.objects.filter(username__in=message_data['students_username'])]
                Conversation.send_group_messages(
                    sender=klass.owner,
                    text=message_data['text'],
                    klass_id=klass.id,
                    students_id=students_id
                )

            if message_data['type'] == 'teacher_message':
                conversation = Conversation.objects.get(student__username=message_data['student_username'],
                                                        klass=klass)

                Message.objects.create(
                    sender=user,
                    conversation=conversation,
                    text=message_data['text'],
                    send_notification=False,
                )

            if message_data['type'] == 'parent_message':
                sender = User.objects.get(username=message_data['sender_username'])
                conversation = Conversation.objects.get(student__username=message_data['student_username'], klass=klass)

                Message.objects.create(
                    sender=sender,
                    conversation=conversation,
                    text=message_data['text'],
                    send_notification=False,
                )


@receiver(student_info_updated)
def update_student_info_inside_classes(sender, student=None, **kwargs):
    if not student:
        return

    new_info = dict(
        image=student.image,
        mother_id=student.mother_id,
        father_id=student.father_id
    )

    ClassStudentMembership.objects.filter(student=student).update(**new_info)
