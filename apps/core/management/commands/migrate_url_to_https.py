from django.core.management.base import BaseCommand

from apps.file.models import File


class Command(BaseCommand):
    help = "Migrate files url from https to https"

    def change_urls(self):
        for file in File.objects.all():
            if file.link.find('https') == -1:
                file.link = file.link.replace('http', 'https', 1)
                file.save()

        print('- Migrate files link to https Successful')

    def handle(self, *args, **options):
        self.change_urls()
