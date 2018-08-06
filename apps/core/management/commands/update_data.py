from os.path import basename

from django.conf import settings
from django.contrib.auth.models import Permission, Group
from django.core.management.base import BaseCommand
from oauth2_provider.models import Application

from apps.file import public_files
from apps.file.models import File
from apps.klass.models import ClassStudentMembership, gen_class_membership_invite_code, Class, gen_class_invite_code
from apps.user.models import User, get_default_user_guide_state, gen_user_friend_invite_code
from apps.klass import class_test_info
from apps.klass.class_test_info import class_test_parents, class_test_students


class Command(BaseCommand):
    help = "Update public data"

    def update_public_files(self):
        image_lists = [
            public_files.student_avatars_male,
            public_files.student_avatars_female,
            public_files.teacher_or_parents_avatars_male,
            public_files.teacher_or_parents_avatars_female,
            public_files.class_images_male,
            public_files.class_images_female,
            public_files.male_class_banner,
            public_files.female_class_banner,
            public_files.mixed_gender_class_banner,
            public_files.experimental_class_banner,
            public_files.badge_images,
            public_files.removed_images,
            public_files.student_avatars_male_grayscale,
            public_files.student_avatars_female_grayscale,
            class_test_info.class_test_image,
            class_test_info.test_class_public_files,
        ]
        for image_list in image_lists:
            for item in image_list:
                try:
                    file_obj = File.objects.get(uuid=item['uuid'])
                except File.DoesNotExist:
                    file_obj = File(uuid=item['uuid'])

                file_obj.is_public = True
                file_obj.orig_name = basename(item['link'])
                file_obj.link = item['link']
                file_obj.save()

        print('- Update Public Files Successful')

    def create_report_permission(self):
        try:
            group_permission = Group.objects.get(name="report_permission")
        except Group.DoesNotExist:
            group_permission = Group(name="report_permission", )
            group_permission.save()

        user_perm = Permission.objects.get(codename="change_user")
        class_perm = Permission.objects.get(codename="change_class")
        post_perm = Permission.objects.get(codename="change_post")
        message_perm = Permission.objects.get(codename="change_message")
        conversation_perm = Permission.objects.get(codename="change_conversation")

        group_permission.permissions.add(user_perm)
        group_permission.permissions.add(class_perm)
        group_permission.permissions.add(post_perm)
        group_permission.permissions.add(conversation_perm)
        group_permission.permissions.add(message_perm)

        print('- Load Group Permission for Report users Successful')

    def create_content_permission(self):
        try:
            group_permission = Group.objects.get(name="content_permission")
        except Group.DoesNotExist:
            group_permission = Group(name="content_permission", )
            group_permission.save()

        change_content_perm = Permission.objects.get(codename="change_content")
        add_content_perm = Permission.objects.get(codename="add_content")
        faq_perm = Permission.objects.get(codename="change_faq")
        upload_file_perm = Permission.objects.get(codename="add_file")

        group_permission.permissions.add(change_content_perm)
        group_permission.permissions.add(add_content_perm)
        group_permission.permissions.add(faq_perm)
        group_permission.permissions.add(upload_file_perm)

        print('- Load Group Permission for Content provider users  Successful')

    def create_report_user(self):
        if not User.objects.filter(username="admin_report").exists():
            user = User.objects.create_user(
                username="admin_report",
                password="password",
                is_active=True,
                is_staff=True,
                gender='M',
            )
            user.groups.add(Group.objects.get(name="report_permission"))

        print('- Load admin_report user Successful')

    def create_content_provider_user(self):
        if not User.objects.filter(username="admin_content").exists():
            user = User.objects.create_user(
                username="admin_content",
                password="password",
                is_active=True,
                is_staff=True,
                gender='M'
            )
            user.groups.add(Group.objects.get(name="content_permission"))

        print('- Load admin_content user Successful')

    def create_class_test_users(self):
        for parent_info in class_test_parents:
            if not User.objects.filter(username=parent_info['username']).exists():
                User.objects._create_user(**parent_info)

        for student_info in class_test_students:
            if not User.objects.filter(username=student_info['username']).exists():
                mother_username = student_info['mother']
                father_username = student_info['father']

                student_info['mother'] = User.objects.get(username=mother_username)
                student_info['father'] = User.objects.get(username=father_username)

                User.objects._create_user(**student_info)

        print('- Load class_test users Successful')

    def create_superuser(self):
        if not User.objects.filter(username="admin").exists():
            user = User.objects.create_user(
                username="admin",
                password="password",
                is_active=True,
                is_staff=True,
                is_superuser=True,
                gender='M'
            )

        print('- Load admin user Successful')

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
        for membership in ClassStudentMembership.objects.filter(first_name=None, last_name=None):
            membership.first_name = membership.student.first_name
            membership.last_name = membership.student.last_name
            membership.save()

        for membership in ClassStudentMembership.objects.filter(gender=None):
            membership.gender = membership.student.gender
            membership.save()

        for membership in ClassStudentMembership.objects.all():
            membership.image = membership.student.image
            membership.mother = membership.student.mother
            membership.father = membership.student.father
            membership.save()

        print('- All invalid student data inside classes were fixed.')

    def fix_unset_friends_invite_code(self):
        for user in User.objects.filter(friend_invite_code=None):
            user.friend_invite_code = gen_user_friend_invite_code()
            user.save()
        print('- All invalid friends invite_code were fixed.')

    def update_user_guide_keys(self):
        default_user_guide_dic = get_default_user_guide_state()

        for user in User.objects.all():
            for key in default_user_guide_dic:
                if not (key in user.user_guide_seen_state):
                    user.user_guide_seen_state[key] = default_user_guide_dic[key]

            user.save()

        print('- Update UserGuide keys Successful')

    def create_oauth_application_for_test(self):
        if settings.DEBUG:
            if not Application.objects.filter(name='server_test_app').exists():
                Application.objects.create(
                    name="server_test_app",
                    client_id="client_id",
                    client_secret="client_secret",
                    client_type="confidential",
                    authorization_grant_type="password"
                )
            print('- Test Applications for OAuth created Successful')

    def handle(self, *args, **options):
        self.update_public_files()
        self.create_report_permission()
        self.create_content_permission()
        self.create_superuser()
        self.create_report_user()
        self.create_content_provider_user()
        self.create_class_test_users()
        self.update_user_guide_keys()

        self.fix_invalid_invite_code()
        self.fix_unset_student_data_inside_class()
        self.fix_unset_friends_invite_code()
        self.create_oauth_application_for_test()
