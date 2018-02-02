from os.path import basename

from django.core.management.base import BaseCommand

from apps.file import public_files
from apps.file.models import File


class Command(BaseCommand):
    help = "Update public files"

    def update_public_files(self):
        image_lists = [
            public_files.student_avatars_male,
            public_files.student_avatars_female,
            public_files.teacher_or_parents_avatars_male,
            public_files.teacher_or_parents_avatars_female,
            public_files.class_images_male,
            public_files.class_images_female,
            public_files.badge_images,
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

    def handle(self, *args, **options):
        self.update_public_files()
