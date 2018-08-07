from django.db import transaction
from contextlib import contextmanager
from oauth2_provider.models import AccessToken, RefreshToken

from apps.badge.models import UserBadge
from apps.conversation.models import Conversation, Message
from apps.file.models import File
from apps.group.models import GroupMembership
from apps.klass.models import ClassStudentMembership, gen_class_membership_invite_code
from apps.klass.signals import parent_joined_classes
from apps.post.models import PostUserActivity
from apps.user.models import User
from utils import exc


def validate_merge_possibility(main_student, minor_student):
    main_student_classes = main_student.joined_classes.all()
    minor_student_classes = minor_student.joined_classes.all()

    if (main_student_classes & minor_student_classes).exists():
        raise exc.TwoStudentHaveClassesInCommonException

    if main_student.mother and minor_student.mother and main_student.mother_id != minor_student.mother_id:
        raise exc.ChildAlreadyHasMotherException

    if main_student.father and minor_student.father and main_student.father_id != minor_student.father_id:
        raise exc.ChildAlreadyHasFatherException


@contextmanager
def call_parent_joined_classes_signal(main_student, minor_student):
    new_klass_ids = [klass.id for klass in minor_student.joined_classes.all()]
    if main_student.mother:
        parent = main_student.mother
    elif main_student.father:
        parent = main_student.father

    yield

    parent_joined_classes.send(sender=None, klass_ids=new_klass_ids, parent=parent, student=main_student)


def merge_students(main_student, minor_student):
    """
    given two student should be separated and don't have any class in common
    :type minor_student: User
    :type main_student: User

    :return: None
    """
    validate_merge_possibility(main_student, minor_student)

    with call_parent_joined_classes_signal(main_student, minor_student):
        with transaction.atomic():
            minor_student = User.objects.select_for_update().get(id=minor_student.id)
            main_student = User.objects.select_for_update().get(id=main_student.id)

            if not main_student.mother:
                main_student.mother = minor_student.mother

            if not main_student.father:
                main_student.father = minor_student.father

            if not main_student.username:
                main_student.username = minor_student.username
                main_student.password = minor_student.password

            main_student.create_date = min(main_student.create_date, minor_student.create_date)
            if not main_student.gender:
                main_student.gender = minor_student.gender

            main_student.new_story_count_for_mother += minor_student.new_story_count_for_mother
            main_student.new_story_count_for_father += minor_student.new_story_count_for_father

            main_student.new_announcement_count_for_mother += minor_student.new_announcement_count_for_mother
            main_student.new_announcement_count_for_father += minor_student.new_announcement_count_for_father

            main_student.new_message_count_for_mother += minor_student.new_message_count_for_mother
            main_student.new_message_count_for_father += minor_student.new_message_count_for_father

            main_student.score += minor_student.score

            # TODO : check content unread_count later.
            main_student.new_content_count += minor_student.new_content_count

            for key, value in minor_student.user_guide_seen_state.items():
                if not value:
                    continue
                main_student.user_guide_seen_state[key] = True

            main_student.save()

            ClassStudentMembership.objects.filter(student_id=minor_student.id).update(
                student=main_student,
                image=main_student.image,
                mother=main_student.mother,
                father=main_student.father
            )
            Conversation.objects.filter(student_id=minor_student.id).update(student_id=main_student.id)
            Message.objects.filter(sender_id=minor_student.id).update(sender_id=main_student.id)

            GroupMembership.objects.filter(user_id=minor_student.id).update(user=main_student)
            UserBadge.objects.filter(user_id=minor_student.id).update(user=main_student)

            PostUserActivity.objects.filter(user_id=minor_student.id).update(user=main_student)
            File.objects.filter(creator_id=minor_student).update(creator=main_student)

            # Third party apps:
            AccessToken.objects.filter(user_id=minor_student.id).update(user=main_student)
            RefreshToken.objects.filter(user_id=minor_student.id).update(user=main_student)

        # TODO : apply merge to fcmDevices
        # TODO : apply merge to Content

    minor_student.delete()


def split_student_by_class(student, klass):
    """

    :type klass: Class
    :type student: User
    """
    new_student = User.objects.create_user(
        username=None,
        password='',
        first_name=student.first_name,
        last_name=student.last_name,
        gender=student.gender,
        image=student.gender,
        is_student=True
    )
    klass_groups = klass.groups.all()
    klass_posts = klass.posts.all()

    for membership in ClassStudentMembership.objects.filter(klass_id=klass.id):
        membership.student = new_student
        membership.mother = None
        membership.father = None
        membership.mother_mobile = None
        membership.father_mobile = None

        membership.invite_code = gen_class_membership_invite_code()

        membership.save()

    GroupMembership.objects.filter(group__in=klass_groups).update(user=new_student)
    PostUserActivity.objects.filter(post__in=klass_posts).update(user=new_student)

    UserBadge.objects.filter(klass_id=klass.id).update(user=new_student)
    File.objects.filter(creator_id=student.id, klass_id=klass.id).update(creator=new_student)
