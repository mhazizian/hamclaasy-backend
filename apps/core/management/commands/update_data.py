from os.path import basename
from django.contrib.auth.models import Permission, Group
from django.core.management.base import BaseCommand

from apps.file import public_files
from apps.file.models import File
from apps.user.models import User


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
            public_files.badge_images,
            public_files.removed_images,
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

        print('- Load Group Permission Successful')

    def create_report_user(self):
        if not User.objects.filter(username="admin_report").exists():
            user = User.objects.create_user(
                username="admin_report",
                password="password",
                is_active=True,
                is_staff=True,
            )
            user.groups.add(Group.objects.get(name="report_permission"))

        print('- Load admin_report user')

    def handle(self, *args, **options):
        self.update_public_files()
        self.create_report_permission()
        self.create_report_user()
