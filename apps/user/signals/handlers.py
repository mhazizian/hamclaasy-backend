import random

from ..signals import new_user
from django.dispatch import receiver

from apps.group.models import Group
from apps.klass.models import ClassStudentMembership
from apps.user.models import User, UserInvitations
from apps.file.public_files import class_test_image
from apps.klass.models import ClassJoinMethod
from apps.conversation.models import Message
from apps.klass.models import Class
from apps.klass.class_test_info import class_test_students, class_test_info
from apps.file.models import File
from django.utils import timezone
from apps.badge.models import Badge


@receiver(new_user)
def create_test_class(sender, user=None, is_created=True, **kwargs):
    if not user:
        return

    if is_created and UserInvitations.objects.filter(invited_mobile=user.mobile).exists():
        UserInvitations.objects.get(invited_mobile=user.mobile).apply_score()

    if user.is_teacher:
        image_uuid = random.choice([obj['uuid'] for obj in class_test_image])
        klass = Class(
            owner=user,
            invite_code=Class.objects.generate_invite_code(),
            image=File.objects.get(uuid=image_uuid),
            **class_test_info,
        )
        klass.save()

        for student_info in class_test_students:
            student = User.objects.get(username=student_info['username'])

            ClassStudentMembership.create(
                student=student,
                klass=klass,
                join_method=ClassJoinMethod.BY_PARENT.value,
                request_date=timezone.now(),
            )

            Message.create_first_message(
                text=klass.welcome_message,
                parent_id=student._parent_id,
                teacher_id=klass.owner_id,
                sender=klass.owner,
                force_first_message=True,
                send_notification=False
            )

        students = klass.students.all().order_by('username')
        group1 = Group.create("هنرمندان", klass, user)
        group1.add_member(students[0])
        group1.add_member(students[2])
        group1.add_member(students[3])

        group1 = Group.create("دانشمندان", klass, user)
        group1.add_member(students[1])
        group1.add_member(students[4])

        klass.update_parents_list()
        Badge.init_klass(klass)
