from django.core.management.base import BaseCommand

from apps.conversation.models import Conversation, ConversationMembers
from apps.file.models import File
from apps.file.public_files import user_banner_category
from apps.klass.models import ClassStudentMembership, gen_class_membership_invite_code, gen_class_invite_code, Class
from apps.user.models import User, gen_user_friend_invite_code
from apps.file import public_files
import random

from utils import exc


class Command(BaseCommand):
    help = "update user guide keys"

    def fix_invalid_invite_code(self):
        for membership in ClassStudentMembership.objects.filter(invite_code=None):
            membership.invite_code = gen_class_membership_invite_code()
            membership.save()

        # TODO : remove following loop after merge with master branch.
        for klass in Class.objects.filter(invite_code=None):
            klass.invite_code = gen_class_invite_code()
            klass.save()

        print('- All None inviteCodes were fixed.')

    def fix_unset_student_data_inside_class(self):
        for membership in ClassStudentMembership.objects.all():
            if membership.gender is None:
                membership.gender = membership.student.gender

            if (not membership.first_name) and (not membership.last_name):
                membership.first_name = membership.student.first_name
                membership.last_name = membership.student.last_name

            membership.image = membership.student.image
            membership.mother = membership.student.mother
            membership.father = membership.student.father

            membership.save()

        print('- All student data inside classes were updated.')

    def fix_unset_friends_invite_code(self):
        for user in User.objects.filter(friend_invite_code=None):
            user.friend_invite_code = gen_user_friend_invite_code()
            user.save()
        print('- All invalid friends invite_code were fixed.')

    def fix_unset_class_banner(self):
        for klass in Class.objects.all().filter(banner=None):
            if klass.is_test_class:
                banner_uuid = random.choice(public_files.class_banner_category['Ex'])['uuid']
            else:
                banner_uuid = random.choice(public_files.class_banner_category[klass.gender])['uuid']

            try:
                banner = File.objects.get(uuid=banner_uuid)
            except File.DoesNotExist:
                raise exc.FileNotFoundException

            klass.banner = banner
            klass.save()

        print('- All classes without banner are fixed.')

    def fix_unset_student_banner(self):
        for student in User.objects.filter(is_student=True, banner=None):
            banner_uuid = random.choice(user_banner_category['student'][student.gender])['uuid']
            student.banner = File.get_by_uuid(banner_uuid)
            student.save()

        print('- All students without banner are fixed.')

    def fix_conversation_membership(self):
        for conversation in Conversation.objects.all().exclude(klass=None):
            student = conversation.student

            if student.mother:
                ConversationMembers.objects.create(user=student.mother, conversation=conversation,
                                                   send_join_message_notification=False)
            if student.father:
                ConversationMembers.objects.create(user=student.father, conversation=conversation,
                                                   send_join_message_notification=False)

        print('- All conversations where father or mather of student were not added, were fixed.')

    def handle(self, *args, **options):
        self.fix_invalid_invite_code()
        self.fix_unset_student_data_inside_class()
        self.fix_unset_friends_invite_code()
        self.fix_unset_class_banner()
        self.fix_unset_student_banner()
        self.fix_conversation_membership()
