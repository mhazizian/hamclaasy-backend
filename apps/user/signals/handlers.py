import random

from ..signals import new_user
from django.dispatch import receiver

from apps.group.models import Group
from apps.klass.models import ClassStudentMembership
from apps.user.models import User, UserInvitations
from apps.klass.models import ClassJoinMethod
from apps.conversation.models import Message
from apps.klass.models import Class
from apps.klass.class_test_info import class_test_students, class_test_info, class_test_image
from apps.file.models import File
from django.utils import timezone
from apps.badge.models import Badge


@receiver(new_user)
def create_test_class(sender, user=None, is_created=True, **kwargs):
    if not user:
        return

    if is_created and UserInvitations.objects.filter(invited_mobile=user.mobile).exists():
        UserInvitations.objects.get(invited_mobile=user.mobile).apply_score()

    if user.is_teacher and (not user.owned_classes.filter(is_test_class=True).exists()):

        klass = Class.objects.create(
            owner=user,
            image_uuid=random.choice([obj['uuid'] for obj in class_test_image]),
            **class_test_info
        )

        for student_info in class_test_students:
            student = User.objects.get(username=student_info['username'])
            klass.accept_student(
                student=student,
                check_for_join_class_request=False,
                send_first_message_notification=False,
                announce_posts_to_new_student=False
            )

        students = klass.students.all().order_by('username')
        group1 = Group.create("هنرمندان", klass, user)
        group1.add_member(students[0])
        group1.add_member(students[2])
        group1.add_member(students[3])

        group1 = Group.create("دانشمندان", klass, user)
        group1.add_member(students[1])
        group1.add_member(students[4])

